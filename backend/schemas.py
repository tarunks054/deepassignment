from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, HttpUrl


class Ingredient(BaseModel):
    quantity: str
    unit: str
    item: str


class NutritionEstimate(BaseModel):
    calories: int
    protein: str
    carbs: str
    fat: str


class ShoppingList(BaseModel):
    dairy: List[str] = []
    produce: List[str] = []
    pantry: List[str] = []
    bakery: List[str] = []
    other: List[str] = []


class RecipeBase(BaseModel):
    url: HttpUrl
    title: str
    cuisine: Optional[str] = None
    prep_time: Optional[str] = None
    cook_time: Optional[str] = None
    total_time: Optional[str] = None
    servings: Optional[int] = None
    difficulty: Optional[str] = None
    ingredients: List[Ingredient]
    instructions: List[str]
    nutrition_estimate: Optional[NutritionEstimate] = None
    substitutions: List[str] = []
    shopping_list: Optional[ShoppingList] = None
    related_recipes: List[str] = []


class RecipeCreate(BaseModel):
    url: HttpUrl


class RecipeOut(RecipeBase):
    id: int
    created_at: datetime

    class Config:
        orm_mode = True


class RecipeSummary(BaseModel):
    id: int
    title: str
    cuisine: Optional[str] = None
    difficulty: Optional[str] = None
    created_at: datetime

    class Config:
        orm_mode = True

