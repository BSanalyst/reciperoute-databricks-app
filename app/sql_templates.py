"""Helpers for loading and rendering SQL files."""

from __future__ import annotations

from pathlib import Path
from string import Template

from app.config import AppConfig


SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


TABLE_NAMES = (
    "recipe",
    "shopping_item",
    "recipe_ingredient",
    "store",
    "store_section",
    "store_item_location",
    "shopping_trip",
    "shopping_trip_recipe",
    "shopping_trip_pantry",
    "shopping_trip_item",
)


def load_sql(filename: str) -> str:
    return (SQL_DIR / filename).read_text(encoding="utf-8")


def render_sql(filename: str, config: AppConfig, **values: object) -> str:
    mapping = {
        "catalog": config.catalog,
        "schema": config.schema,
        "schema_name": config.schema_name,
        **{name: config.table(name) for name in TABLE_NAMES},
        **values,
    }
    return Template(load_sql(filename)).safe_substitute(mapping)


def quote_sql_string(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"

