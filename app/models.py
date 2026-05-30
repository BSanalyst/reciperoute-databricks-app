"""Small typed values passed between the Streamlit UI and data layer."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SelectedRecipe:
    recipe_id: str
    requested_servings: float


@dataclass(frozen=True)
class PantryDeduction:
    shopping_item_id: str
    quantity_available: float
    unit: str

