from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import JSON, Column, DateTime, Integer, String, Text

from .db import Base


class Recipe(Base):
    __tablename__ = "recipes"

    id = Column(Integer, primary_key=True, index=True)
    url = Column(String(1024), unique=True, nullable=False, index=True)
    title = Column(String(255), nullable=False)
    cuisine = Column(String(100), nullable=True)
    prep_time = Column(String(50), nullable=True)
    cook_time = Column(String(50), nullable=True)
    total_time = Column(String(50), nullable=True)
    servings = Column(Integer, nullable=True)
    difficulty = Column(String(20), nullable=True)

    ingredients = Column(JSON, nullable=False)
    instructions = Column(JSON, nullable=False)
    nutrition_estimate = Column(JSON, nullable=True)
    substitutions = Column(JSON, nullable=True)
    shopping_list = Column(JSON, nullable=True)
    related_recipes = Column(JSON, nullable=True)

    raw_html = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

