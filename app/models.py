"""Small typed values passed between the Streamlit UI and data layer."""

from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


@dataclass(frozen=True)
class SelectedRecipe:
    recipe_id: str
    requested_servings: float


@dataclass(frozen=True)
class PantryDeduction:
    shopping_item_id: str
    quantity_available: float
    unit: str


@dataclass(frozen=True)
class RecipeIngredientInput:
    shopping_item_id: str
    quantity: float
    unit: str
    raw_description: str


@dataclass(frozen=True)
class RecipeInput:
    recipe_id: str
    recipe_name: str
    source_type: str
    source_url: str | None
    normalised_url: str | None
    base_servings: float
    ingredients: list[RecipeIngredientInput]


def normalise_recipe_url(url: str | None) -> str | None:
    if not url:
        return None

    stripped = url.strip()
    if not stripped:
        return None

    parsed = urlsplit(stripped)
    if not parsed.scheme:
        parsed = urlsplit(f"https://{stripped}")

    scheme = parsed.scheme.lower()
    hostname = (parsed.hostname or "").lower()
    port = parsed.port
    netloc = hostname
    if port and not ((scheme == "https" and port == 443) or (scheme == "http" and port == 80)):
        netloc = f"{hostname}:{port}"

    path = parsed.path.rstrip("/") or "/"
    query = urlencode(sorted(parse_qsl(parsed.query, keep_blank_values=True)))
    return urlunsplit((scheme, netloc, path, query, ""))


def build_route_signature(
    recipes: list[SelectedRecipe],
    pantry: list[PantryDeduction],
    store_id: str,
) -> tuple:
    recipe_values = tuple(
        sorted((recipe.recipe_id, float(recipe.requested_servings)) for recipe in recipes)
    )
    pantry_values = tuple(
        sorted(
            (
                item.shopping_item_id,
                item.unit,
                float(item.quantity_available),
            )
            for item in pantry
            if item.quantity_available > 0
        )
    )
    return store_id, recipe_values, pantry_values


def route_needs_regeneration(
    route_rows: list[dict],
    saved_signature: tuple | None,
    current_signature: tuple,
) -> bool:
    return bool(route_rows) and saved_signature != current_signature

