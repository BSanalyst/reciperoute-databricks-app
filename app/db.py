"""Repository abstractions for RecipeRoute data access."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterable
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from string import Template
from typing import Any, Iterator, Protocol

from app.config import AppConfig
from app.models import PantryDeduction, RecipeInput, SelectedRecipe
from app.seed_data import (
    RECIPES,
    RECIPE_INGREDIENTS,
    SHOPPING_ITEMS,
    STORES,
    STORE_ITEM_LOCATIONS,
    STORE_SECTIONS,
)
from app.sql_templates import TABLE_NAMES, load_sql, quote_sql_string, render_sql


DEFAULT_LOCAL_DB_PATH = Path(__file__).resolve().parent.parent / ".local" / "reciperoute_demo.db"


class DuplicateRecipeUrlError(ValueError):
    """Raised when a website recipe URL already belongs to a saved recipe."""

    def __init__(self, existing_recipe: dict[str, Any]) -> None:
        self.existing_recipe = existing_recipe
        super().__init__(
            f"Recipe URL already saved as {existing_recipe['recipe_name']}."
        )


class RecipeRouteRepository(Protocol):
    """Data operations needed by the Phase 1 Streamlit workflow."""

    def list_recipes(self) -> list[dict[str, Any]]:
        ...

    def get_recipe(self, recipe_id: str) -> dict[str, Any] | None:
        ...

    def find_recipe_by_normalised_url(
        self, normalised_url: str
    ) -> dict[str, Any] | None:
        ...

    def save_recipe(self, recipe: RecipeInput) -> None:
        ...

    def list_shopping_items(self) -> list[dict[str, Any]]:
        ...

    def list_stores(self) -> list[dict[str, Any]]:
        ...

    def list_store_sections(self, store_id: str) -> list[dict[str, Any]]:
        ...

    def save_draft_trip(
        self,
        trip_id: str,
        trip_name: str,
        store_id: str,
        recipes: list[SelectedRecipe],
        pantry: list[PantryDeduction],
    ) -> None:
        ...

    def get_ingredient_review(self, trip_id: str) -> list[dict[str, Any]]:
        ...

    def generate_route(self, trip_id: str) -> list[dict[str, Any]]:
        ...

    def save_route_snapshot(
        self, trip_id: str, route_rows: list[dict[str, Any]]
    ) -> None:
        ...

    def update_store_item_location(
        self, store_id: str, shopping_item_id: str, section_id: str
    ) -> None:
        ...

    def get_item_location(
        self, store_id: str, shopping_item_id: str
    ) -> dict[str, Any] | None:
        ...


def create_repository(config: AppConfig) -> RecipeRouteRepository:
    if config.use_local_demo:
        return LocalRecipeRouteRepository()
    return DatabricksRecipeRouteRepository(config)


class LocalRecipeRouteRepository:
    """SQLite implementation for local demos and repeatable tests.

    It is intentionally small, but route generation still runs through SQL.
    Databricks workspaces should use DatabricksRecipeRouteRepository.
    """

    def __init__(self, db_path: str | Path | None = None) -> None:
        self._db_path = Path(db_path) if db_path else DEFAULT_LOCAL_DB_PATH
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialise()

    def list_recipes(self) -> list[dict[str, Any]]:
        return self._fetch_all(
            "SELECT recipe_id, recipe_name, source_type, source_url, normalised_url, base_servings "
            "FROM recipe ORDER BY recipe_name"
        )

    def get_recipe(self, recipe_id: str) -> dict[str, Any] | None:
        rows = self._fetch_all(
            """
            SELECT recipe_id, recipe_name, source_type, source_url,
                   normalised_url, base_servings
            FROM recipe
            WHERE recipe_id = ?
            """,
            (recipe_id,),
        )
        return rows[0] if rows else None

    def find_recipe_by_normalised_url(
        self, normalised_url: str
    ) -> dict[str, Any] | None:
        rows = self._fetch_all(
            """
            SELECT recipe_id, recipe_name, source_type, source_url,
                   normalised_url, base_servings
            FROM recipe
            WHERE normalised_url = ?
            """,
            (normalised_url,),
        )
        return rows[0] if rows else None

    def save_recipe(self, recipe: RecipeInput) -> None:
        if recipe.normalised_url:
            existing_recipe = self.find_recipe_by_normalised_url(recipe.normalised_url)
            if existing_recipe and existing_recipe["recipe_id"] != recipe.recipe_id:
                raise DuplicateRecipeUrlError(existing_recipe)

        now = _utc_now()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO recipe
                  (recipe_id, recipe_name, source_type, source_url, normalised_url,
                   base_servings, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(recipe_id) DO UPDATE SET
                  recipe_name = excluded.recipe_name,
                  source_type = excluded.source_type,
                  source_url = excluded.source_url,
                  normalised_url = excluded.normalised_url,
                  base_servings = excluded.base_servings,
                  updated_at = excluded.updated_at
                """,
                (
                    recipe.recipe_id,
                    recipe.recipe_name,
                    recipe.source_type,
                    recipe.source_url,
                    recipe.normalised_url,
                    recipe.base_servings,
                    now,
                    now,
                ),
            )
            conn.execute(
                "DELETE FROM recipe_ingredient WHERE recipe_id = ?",
                (recipe.recipe_id,),
            )
            conn.executemany(
                """
                INSERT INTO recipe_ingredient
                  (recipe_ingredient_id, recipe_id, shopping_item_id,
                   raw_description, quantity, unit, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        f"{recipe.recipe_id}-ingredient-{index + 1}",
                        recipe.recipe_id,
                        ingredient.shopping_item_id,
                        ingredient.raw_description,
                        ingredient.quantity,
                        ingredient.unit,
                        now,
                    )
                    for index, ingredient in enumerate(recipe.ingredients)
                ],
            )

    def list_shopping_items(self) -> list[dict[str, Any]]:
        return self._fetch_all(
            "SELECT shopping_item_id, item_name, default_section_name "
            "FROM shopping_item ORDER BY item_name"
        )

    def list_stores(self) -> list[dict[str, Any]]:
        return self._fetch_all(
            "SELECT store_id, store_name, branch_name FROM store ORDER BY store_name"
        )

    def list_store_sections(self, store_id: str) -> list[dict[str, Any]]:
        return self._fetch_all(
            "SELECT store_id, section_id, section_name, walk_order "
            "FROM store_section WHERE store_id = ? ORDER BY walk_order",
            (store_id,),
        )

    def save_draft_trip(
        self,
        trip_id: str,
        trip_name: str,
        store_id: str,
        recipes: list[SelectedRecipe],
        pantry: list[PantryDeduction],
    ) -> None:
        now = _utc_now()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO shopping_trip
                  (trip_id, trip_name, store_id, status, created_at, updated_at)
                VALUES (?, ?, ?, 'draft', ?, ?)
                ON CONFLICT(trip_id) DO UPDATE SET
                  trip_name = excluded.trip_name,
                  store_id = excluded.store_id,
                  status = 'draft',
                  updated_at = excluded.updated_at
                """,
                (trip_id, trip_name, store_id, now, now),
            )
            conn.execute(
                "DELETE FROM shopping_trip_recipe WHERE trip_id = ?", (trip_id,)
            )
            conn.executemany(
                """
                INSERT INTO shopping_trip_recipe
                  (trip_id, recipe_id, requested_servings)
                VALUES (?, ?, ?)
                """,
                [
                    (trip_id, recipe.recipe_id, recipe.requested_servings)
                    for recipe in recipes
                ],
            )
            conn.execute(
                "DELETE FROM shopping_trip_pantry WHERE trip_id = ?", (trip_id,)
            )
            conn.executemany(
                """
                INSERT INTO shopping_trip_pantry
                  (trip_id, shopping_item_id, quantity_available, unit)
                VALUES (?, ?, ?, ?)
                """,
                [
                    (
                        trip_id,
                        item.shopping_item_id,
                        item.quantity_available,
                        item.unit,
                    )
                    for item in pantry
                    if item.quantity_available > 0
                ],
            )

    def get_ingredient_review(self, trip_id: str) -> list[dict[str, Any]]:
        sql = _render_local_sql(
            "ingredient_review.sql", trip_id=quote_sql_string(trip_id)
        )
        return self._fetch_all(sql)

    def generate_route(self, trip_id: str) -> list[dict[str, Any]]:
        sql = _render_local_sql("shopping_route.sql", trip_id=quote_sql_string(trip_id))
        return self._fetch_all(sql)

    def save_route_snapshot(
        self, trip_id: str, route_rows: list[dict[str, Any]]
    ) -> None:
        generated_at = _utc_now()
        with self._connect() as conn:
            conn.execute(
                "DELETE FROM shopping_trip_item WHERE trip_id = ?", (trip_id,)
            )
            conn.executemany(
                """
                INSERT INTO shopping_trip_item
                  (trip_id, shopping_item_id, item_name, quantity_to_buy, unit,
                   section_id, section_name, walk_order, checked_off, generated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, ?)
                """,
                [
                    (
                        trip_id,
                        row["shopping_item_id"],
                        row["item_name"],
                        row["quantity_to_buy"],
                        row["unit"],
                        row.get("section_id"),
                        row["section_name"],
                        row["walk_order"],
                        generated_at,
                    )
                    for row in route_rows
                ],
            )

    def update_store_item_location(
        self, store_id: str, shopping_item_id: str, section_id: str
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO store_item_location
                  (store_id, shopping_item_id, section_id, assignment_source, updated_at)
                VALUES (?, ?, ?, 'user_correction', ?)
                ON CONFLICT(store_id, shopping_item_id) DO UPDATE SET
                  section_id = excluded.section_id,
                  assignment_source = 'user_correction',
                  updated_at = excluded.updated_at
                """,
                (store_id, shopping_item_id, section_id, _utc_now()),
            )

    def get_item_location(
        self, store_id: str, shopping_item_id: str
    ) -> dict[str, Any] | None:
        rows = self._fetch_all(
            """
            SELECT
              sil.store_id,
              sil.shopping_item_id,
              si.item_name,
              sil.section_id,
              ss.section_name,
              ss.walk_order,
              sil.assignment_source
            FROM store_item_location sil
            INNER JOIN shopping_item si
              ON si.shopping_item_id = sil.shopping_item_id
            LEFT JOIN store_section ss
              ON ss.store_id = sil.store_id
             AND ss.section_id = sil.section_id
            WHERE sil.store_id = ?
              AND sil.shopping_item_id = ?
            """,
            (store_id, shopping_item_id),
        )
        return rows[0] if rows else None

    def _initialise(self) -> None:
        with self._connect() as conn:
            self._create_schema(conn)
            self._seed(conn)

    def _create_schema(self, conn: sqlite3.Connection) -> None:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS recipe (
              recipe_id TEXT PRIMARY KEY,
              recipe_name TEXT NOT NULL,
              source_type TEXT NOT NULL,
              source_url TEXT,
              normalised_url TEXT,
              base_servings REAL NOT NULL,
              created_at TEXT NOT NULL,
              updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS shopping_item (
              shopping_item_id TEXT PRIMARY KEY,
              item_name TEXT NOT NULL,
              default_section_name TEXT NOT NULL,
              created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS recipe_ingredient (
              recipe_ingredient_id TEXT PRIMARY KEY,
              recipe_id TEXT NOT NULL,
              shopping_item_id TEXT NOT NULL,
              raw_description TEXT NOT NULL,
              quantity REAL NOT NULL,
              unit TEXT NOT NULL,
              created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS store (
              store_id TEXT PRIMARY KEY,
              store_name TEXT NOT NULL,
              branch_name TEXT NOT NULL,
              created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS store_section (
              store_id TEXT NOT NULL,
              section_id TEXT NOT NULL,
              section_name TEXT NOT NULL,
              walk_order INTEGER NOT NULL,
              PRIMARY KEY (store_id, section_id)
            );
            CREATE TABLE IF NOT EXISTS store_item_location (
              store_id TEXT NOT NULL,
              shopping_item_id TEXT NOT NULL,
              section_id TEXT NOT NULL,
              assignment_source TEXT NOT NULL,
              updated_at TEXT NOT NULL,
              PRIMARY KEY (store_id, shopping_item_id)
            );
            CREATE TABLE IF NOT EXISTS shopping_trip (
              trip_id TEXT PRIMARY KEY,
              trip_name TEXT NOT NULL,
              store_id TEXT NOT NULL,
              status TEXT NOT NULL,
              created_at TEXT NOT NULL,
              updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS shopping_trip_recipe (
              trip_id TEXT NOT NULL,
              recipe_id TEXT NOT NULL,
              requested_servings REAL NOT NULL,
              PRIMARY KEY (trip_id, recipe_id)
            );
            CREATE TABLE IF NOT EXISTS shopping_trip_pantry (
              trip_id TEXT NOT NULL,
              shopping_item_id TEXT NOT NULL,
              quantity_available REAL NOT NULL,
              unit TEXT NOT NULL,
              PRIMARY KEY (trip_id, shopping_item_id, unit)
            );
            CREATE TABLE IF NOT EXISTS shopping_trip_item (
              trip_id TEXT NOT NULL,
              shopping_item_id TEXT NOT NULL,
              item_name TEXT NOT NULL,
              quantity_to_buy REAL NOT NULL,
              unit TEXT NOT NULL,
              section_id TEXT,
              section_name TEXT NOT NULL,
              walk_order INTEGER NOT NULL,
              checked_off INTEGER NOT NULL,
              generated_at TEXT NOT NULL
            );
            """
        )

    def _seed(self, conn: sqlite3.Connection) -> None:
        now = _utc_now()
        conn.executemany(
                """
                INSERT OR IGNORE INTO recipe
                  (recipe_id, recipe_name, source_type, source_url, normalised_url,
                   base_servings, created_at, updated_at)
                VALUES
                  (:recipe_id, :recipe_name, :source_type, :source_url,
                   :normalised_url, :base_servings, :created_at, :updated_at)
                """,
                [_with_timestamps(recipe, now, updated=True) for recipe in RECIPES],
            )
        conn.executemany(
                """
                INSERT OR IGNORE INTO shopping_item
                  (shopping_item_id, item_name, default_section_name, created_at)
                VALUES
                  (:shopping_item_id, :item_name, :default_section_name, :created_at)
                """,
                [_with_timestamps(item, now) for item in SHOPPING_ITEMS],
            )
        conn.executemany(
                """
                INSERT OR IGNORE INTO recipe_ingredient
                  (recipe_ingredient_id, recipe_id, shopping_item_id,
                   raw_description, quantity, unit, created_at)
                VALUES
                  (:recipe_ingredient_id, :recipe_id, :shopping_item_id,
                   :raw_description, :quantity, :unit, :created_at)
                """,
                [_with_timestamps(item, now) for item in RECIPE_INGREDIENTS],
            )
        conn.executemany(
                """
                INSERT OR IGNORE INTO store
                  (store_id, store_name, branch_name, created_at)
                VALUES
                  (:store_id, :store_name, :branch_name, :created_at)
                """,
                [_with_timestamps(store, now) for store in STORES],
            )
        conn.executemany(
                """
                INSERT OR IGNORE INTO store_section
                  (store_id, section_id, section_name, walk_order)
                VALUES
                  (:store_id, :section_id, :section_name, :walk_order)
                """,
                STORE_SECTIONS,
            )
        conn.executemany(
                """
                INSERT OR IGNORE INTO store_item_location
                  (store_id, shopping_item_id, section_id, assignment_source, updated_at)
                VALUES
                  (:store_id, :shopping_item_id, :section_id,
                   :assignment_source, :updated_at)
                """,
                [
                    _with_timestamps(item, now, updated=True)
                    for item in STORE_ITEM_LOCATIONS
                ],
            )

    def _fetch_all(
        self, sql: str, params: Iterable[Any] | None = None
    ) -> list[dict[str, Any]]:
        with self._connect() as conn:
            cursor = conn.execute(sql, tuple(params or ()))
            return [dict(row) for row in cursor.fetchall()]

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self._db_path, timeout=30)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()


class DatabricksRecipeRouteRepository:
    """Databricks SQL implementation for the deployed app."""

    def __init__(self, config: AppConfig) -> None:
        self._config = config

    def list_recipes(self) -> list[dict[str, Any]]:
        return self._fetch_all(
            f"""
            SELECT recipe_id, recipe_name, source_type, source_url,
                   normalised_url, base_servings
            FROM {self._config.table("recipe")}
            ORDER BY recipe_name
            """
        )

    def get_recipe(self, recipe_id: str) -> dict[str, Any] | None:
        rows = self._fetch_all(
            f"""
            SELECT recipe_id, recipe_name, source_type, source_url,
                   normalised_url, base_servings
            FROM {self._config.table("recipe")}
            WHERE recipe_id = {quote_sql_string(recipe_id)}
            """
        )
        return rows[0] if rows else None

    def find_recipe_by_normalised_url(
        self, normalised_url: str
    ) -> dict[str, Any] | None:
        rows = self._fetch_all(
            f"""
            SELECT recipe_id, recipe_name, source_type, source_url,
                   normalised_url, base_servings
            FROM {self._config.table("recipe")}
            WHERE normalised_url = {quote_sql_string(normalised_url)}
            """
        )
        return rows[0] if rows else None

    def save_recipe(self, recipe: RecipeInput) -> None:
        if recipe.normalised_url:
            existing_recipe = self.find_recipe_by_normalised_url(recipe.normalised_url)
            if existing_recipe and existing_recipe["recipe_id"] != recipe.recipe_id:
                raise DuplicateRecipeUrlError(existing_recipe)

        recipe_id_sql = quote_sql_string(recipe.recipe_id)
        statements = [
            f"""
            DELETE FROM {self._config.table("recipe_ingredient")}
            WHERE recipe_id = {recipe_id_sql}
            """,
            f"""
            DELETE FROM {self._config.table("recipe")}
            WHERE recipe_id = {recipe_id_sql}
            """,
            f"""
            INSERT INTO {self._config.table("recipe")}
              (recipe_id, recipe_name, source_type, source_url, normalised_url,
               base_servings, created_at, updated_at)
            VALUES
              ({recipe_id_sql},
               {quote_sql_string(recipe.recipe_name)},
               {quote_sql_string(recipe.source_type)},
               {_sql_value(recipe.source_url)},
               {_sql_value(recipe.normalised_url)},
               {recipe.base_servings},
               current_timestamp(),
               current_timestamp())
            """,
        ]
        ingredient_rows = [
            (
                f"{recipe.recipe_id}-ingredient-{index + 1}",
                recipe.recipe_id,
                ingredient.shopping_item_id,
                ingredient.raw_description,
                ingredient.quantity,
                ingredient.unit,
                "current_timestamp()",
            )
            for index, ingredient in enumerate(recipe.ingredients)
        ]
        statements.extend(
            self._insert_values_sql(
                "recipe_ingredient",
                (
                    "recipe_ingredient_id",
                    "recipe_id",
                    "shopping_item_id",
                    "raw_description",
                    "quantity",
                    "unit",
                    "created_at",
                ),
                ingredient_rows,
                raw_last_value=True,
            )
        )
        self._execute_many(statements)

    def list_shopping_items(self) -> list[dict[str, Any]]:
        return self._fetch_all(
            f"""
            SELECT shopping_item_id, item_name, default_section_name
            FROM {self._config.table("shopping_item")}
            ORDER BY item_name
            """
        )

    def list_stores(self) -> list[dict[str, Any]]:
        return self._fetch_all(
            f"""
            SELECT store_id, store_name, branch_name
            FROM {self._config.table("store")}
            ORDER BY store_name
            """
        )

    def list_store_sections(self, store_id: str) -> list[dict[str, Any]]:
        return self._fetch_all(
            f"""
            SELECT store_id, section_id, section_name, walk_order
            FROM {self._config.table("store_section")}
            WHERE store_id = {quote_sql_string(store_id)}
            ORDER BY walk_order
            """
        )

    def save_draft_trip(
        self,
        trip_id: str,
        trip_name: str,
        store_id: str,
        recipes: list[SelectedRecipe],
        pantry: list[PantryDeduction],
    ) -> None:
        trip_id_sql = quote_sql_string(trip_id)
        trip_name_sql = quote_sql_string(trip_name)
        store_id_sql = quote_sql_string(store_id)
        self._execute(
            f"""
            MERGE INTO {self._config.table("shopping_trip")} target
            USING (
              SELECT
                {trip_id_sql} AS trip_id,
                {trip_name_sql} AS trip_name,
                {store_id_sql} AS store_id
            ) source
            ON target.trip_id = source.trip_id
            WHEN MATCHED THEN UPDATE SET
              target.trip_name = source.trip_name,
              target.store_id = source.store_id,
              target.status = 'draft',
              target.updated_at = current_timestamp()
            WHEN NOT MATCHED THEN INSERT
              (trip_id, trip_name, store_id, status, created_at, updated_at)
            VALUES
              (source.trip_id, source.trip_name, source.store_id, 'draft',
               current_timestamp(), current_timestamp())
            """
        )
        self._execute(
            f"DELETE FROM {self._config.table('shopping_trip_recipe')} "
            f"WHERE trip_id = {trip_id_sql}"
        )
        self._execute_many(
            self._insert_values_sql(
                "shopping_trip_recipe",
                ("trip_id", "recipe_id", "requested_servings"),
                (
                    (
                        trip_id,
                        recipe.recipe_id,
                        recipe.requested_servings,
                    )
                    for recipe in recipes
                ),
            )
        )
        self._execute(
            f"DELETE FROM {self._config.table('shopping_trip_pantry')} "
            f"WHERE trip_id = {trip_id_sql}"
        )
        pantry_rows = [
            (
                trip_id,
                item.shopping_item_id,
                item.quantity_available,
                item.unit,
            )
            for item in pantry
            if item.quantity_available > 0
        ]
        self._execute_many(
            self._insert_values_sql(
                "shopping_trip_pantry",
                ("trip_id", "shopping_item_id", "quantity_available", "unit"),
                pantry_rows,
            )
        )

    def get_ingredient_review(self, trip_id: str) -> list[dict[str, Any]]:
        sql = render_sql(
            "ingredient_review.sql",
            self._config,
            trip_id=quote_sql_string(trip_id),
        )
        return self._fetch_all(sql)

    def generate_route(self, trip_id: str) -> list[dict[str, Any]]:
        sql = render_sql(
            "shopping_route.sql", self._config, trip_id=quote_sql_string(trip_id)
        )
        return self._fetch_all(sql)

    def save_route_snapshot(
        self, trip_id: str, route_rows: list[dict[str, Any]]
    ) -> None:
        trip_id_sql = quote_sql_string(trip_id)
        self._execute(
            f"DELETE FROM {self._config.table('shopping_trip_item')} "
            f"WHERE trip_id = {trip_id_sql}"
        )
        rows = [
            (
                trip_id,
                row["shopping_item_id"],
                row["item_name"],
                row["quantity_to_buy"],
                row["unit"],
                row.get("section_id"),
                row["section_name"],
                row["walk_order"],
                False,
            )
            for row in route_rows
        ]
        self._execute_many(
            self._insert_values_sql(
                "shopping_trip_item",
                (
                    "trip_id",
                    "shopping_item_id",
                    "item_name",
                    "quantity_to_buy",
                    "unit",
                    "section_id",
                    "section_name",
                    "walk_order",
                    "checked_off",
                    "generated_at",
                ),
                [(*row, "current_timestamp()") for row in rows],
                raw_last_value=True,
            )
        )

    def update_store_item_location(
        self, store_id: str, shopping_item_id: str, section_id: str
    ) -> None:
        self._execute(
            f"""
            MERGE INTO {self._config.table("store_item_location")} target
            USING (
              SELECT
                {quote_sql_string(store_id)} AS store_id,
                {quote_sql_string(shopping_item_id)} AS shopping_item_id,
                {quote_sql_string(section_id)} AS section_id
            ) source
            ON target.store_id = source.store_id
             AND target.shopping_item_id = source.shopping_item_id
            WHEN MATCHED THEN UPDATE SET
              target.section_id = source.section_id,
              target.assignment_source = 'user_correction',
              target.updated_at = current_timestamp()
            WHEN NOT MATCHED THEN INSERT
              (store_id, shopping_item_id, section_id, assignment_source, updated_at)
            VALUES
              (source.store_id, source.shopping_item_id, source.section_id,
               'user_correction', current_timestamp())
            """
        )

    def get_item_location(
        self, store_id: str, shopping_item_id: str
    ) -> dict[str, Any] | None:
        rows = self._fetch_all(
            f"""
            SELECT
              sil.store_id,
              sil.shopping_item_id,
              si.item_name,
              sil.section_id,
              ss.section_name,
              ss.walk_order,
              sil.assignment_source
            FROM {self._config.table("store_item_location")} sil
            INNER JOIN {self._config.table("shopping_item")} si
              ON si.shopping_item_id = sil.shopping_item_id
            LEFT JOIN {self._config.table("store_section")} ss
              ON ss.store_id = sil.store_id
             AND ss.section_id = sil.section_id
            WHERE sil.store_id = {quote_sql_string(store_id)}
              AND sil.shopping_item_id = {quote_sql_string(shopping_item_id)}
            """
        )
        return rows[0] if rows else None

    def _connect(self) -> Any:
        try:
            from databricks import sql
            from databricks.sdk.core import Config
        except ImportError as exc:
            raise RuntimeError(
                "databricks-sql-connector and databricks-sdk are required for "
                "Databricks SQL mode. "
                "Set RECIPEROUTE_LOCAL_DEMO=true only for the local SQLite demo."
            ) from exc

        http_path = self._config.warehouse_http_path
        if not http_path:
            raise RuntimeError(
                "DATABRICKS_WAREHOUSE_ID is required. Attach a SQL Warehouse "
                "resource to the Databricks App with key 'sql-warehouse'."
            )

        cfg = Config()
        return sql.connect(
            server_hostname=cfg.host,
            http_path=http_path,
            credentials_provider=lambda: cfg.authenticate,
        )

    def _fetch_all(self, sql: str) -> list[dict[str, Any]]:
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(sql)
                columns = [description[0] for description in cursor.description]
                return [dict(zip(columns, row)) for row in cursor.fetchall()]

    def _execute(self, sql: str) -> None:
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(sql)

    def _execute_many(self, sql_statements: list[str]) -> None:
        if not sql_statements:
            return
        with self._connect() as connection:
            with connection.cursor() as cursor:
                for statement in sql_statements:
                    cursor.execute(statement)

    def _insert_values_sql(
        self,
        table_name: str,
        columns: tuple[str, ...],
        rows: Iterable[tuple[Any, ...]],
        *,
        raw_last_value: bool = False,
    ) -> list[str]:
        statements: list[str] = []
        for row in rows:
            rendered_values = []
            for index, value in enumerate(row):
                use_raw = raw_last_value and index == len(row) - 1
                rendered_values.append(_sql_value(value, raw=use_raw))
            statements.append(
                f"""
                INSERT INTO {self._config.table(table_name)}
                  ({", ".join(columns)})
                VALUES
                  ({", ".join(rendered_values)})
                """
            )
        return statements


def _render_local_sql(filename: str, **values: object) -> str:
    mapping = {name: name for name in TABLE_NAMES}
    mapping.update(values)
    return Template(load_sql(filename)).safe_substitute(mapping)


def _with_timestamps(
    row: dict[str, Any], now: str, *, updated: bool = False
) -> dict[str, Any]:
    seeded = {**row, "created_at": now}
    if updated:
        seeded["updated_at"] = now
    return seeded


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _sql_value(value: Any, *, raw: bool = False) -> str:
    if raw:
        return str(value)
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int | float):
        return str(value)
    return quote_sql_string(str(value))
