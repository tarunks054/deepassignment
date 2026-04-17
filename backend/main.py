from typing import List

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from . import llm, models, scraping
from .db import Base, SessionLocal, engine
from .llm import LLMNotConfiguredError
from .schemas import RecipeCreate, RecipeOut, RecipeSummary


Base.metadata.create_all(bind=engine)

app = FastAPI(title="Recipe Extractor & Meal Planner")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/api/recipes/extract", response_model=RecipeOut)
def extract_recipe(payload: RecipeCreate, db: Session = Depends(get_db)):
    url = str(payload.url)

    # Optional simple cache: return existing recipe for same URL
    existing = db.query(models.Recipe).filter(models.Recipe.url == url).first()
    if existing:
        return existing

    try:
        raw_html, page_text = scraping.fetch_and_parse(url)
    except scraping.ScrapingError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    try:
        llm_result = llm.extract_recipe(page_text)
    except LLMNotConfiguredError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"LLM failed: {exc}") from exc

    if not llm_result.get("title"):
        raise HTTPException(
            status_code=422,
            detail="Could not confidently extract a recipe from this URL.",
        )

    recipe = models.Recipe(
        url=url,
        title=llm_result.get("title") or "Untitled Recipe",
        cuisine=llm_result.get("cuisine"),
        prep_time=llm_result.get("prep_time"),
        cook_time=llm_result.get("cook_time"),
        total_time=llm_result.get("total_time"),
        servings=llm_result.get("servings"),
        difficulty=llm_result.get("difficulty"),
        ingredients=llm_result.get("ingredients") or [],
        instructions=llm_result.get("instructions") or [],
        nutrition_estimate=llm_result.get("nutrition_estimate") or {},
        substitutions=llm_result.get("substitutions") or [],
        shopping_list=llm_result.get("shopping_list") or {},
        related_recipes=llm_result.get("related_recipes") or [],
        raw_html=raw_html,
    )

    db.add(recipe)
    db.commit()
    db.refresh(recipe)

    return recipe


@app.get("/api/recipes", response_model=List[RecipeSummary])
def list_recipes(db: Session = Depends(get_db)):
    recipes = (
        db.query(models.Recipe)
        .order_by(models.Recipe.created_at.desc())
        .all()
    )
    return recipes


@app.get("/api/recipes/{recipe_id}", response_model=RecipeOut)
def get_recipe(recipe_id: int, db: Session = Depends(get_db)):
    recipe = db.query(models.Recipe).filter(models.Recipe.id == recipe_id).first()
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return recipe

