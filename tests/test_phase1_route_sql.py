from __future__ import annotations

import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from app.config import AppConfig
from app.db import LocalRecipeRouteRepository
from app.models import PantryDeduction, SelectedRecipe
from app.seed_data import (
    RECIPES,
    SHOPPING_ITEMS,
    STORES,
    STORE_ITEM_LOCATIONS,
    STORE_SECTIONS,
)


def test_seed_data_meets_phase1_contract() -> None:
    assert len(RECIPES) >= 3
    assert len(SHOPPING_ITEMS) >= 12
    assert len(STORES) == 1
    assert len(STORE_SECTIONS) >= 6


def test_local_demo_requires_explicit_environment_flag() -> None:
    old_values = {
        name: os.environ.get(name)
        for name in (
            "RECIPEROUTE_LOCAL_DEMO",
            "DATABRICKS_WAREHOUSE_ID",
        )
    }
    try:
        for name in old_values:
            os.environ.pop(name, None)

        config = AppConfig.from_env()
        assert not config.use_local_demo
        assert config.configuration_error() is not None

        os.environ["RECIPEROUTE_LOCAL_DEMO"] = "true"
        local_config = AppConfig.from_env()
        assert local_config.use_local_demo
        assert local_config.configuration_error() is None
    finally:
        for name, value in old_values.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value


def test_deployed_mode_requires_warehouse_resource() -> None:
    config = AppConfig(use_local_demo=False, databricks_warehouse_id=None)

    assert config.configuration_error() is not None
    assert "DATABRICKS_WAREHOUSE_ID" in config.configuration_error()
    assert "sql-warehouse" in config.configuration_error()


def test_deployed_mode_builds_sql_warehouse_http_path() -> None:
    config = AppConfig(use_local_demo=False, databricks_warehouse_id="abc123")

    assert config.configuration_error() is None
    assert config.warehouse_http_path == "/sql/1.0/warehouses/abc123"


def test_coconut_milk_demo_starts_in_tins_and_sauces() -> None:
    sections = {
        section["section_id"]: section["section_name"] for section in STORE_SECTIONS
    }
    coconut_location = next(
        row
        for row in STORE_ITEM_LOCATIONS
        if row["shopping_item_id"] == "coconut-milk"
    )
    assert sections[coconut_location["section_id"]] == "Tins and Sauces"
    assert sections["world-foods"] == "World Foods"


def test_local_repository_setup_loads_seed_data() -> None:
    with TemporaryDirectory() as temp_dir:
        repository = LocalRecipeRouteRepository(_demo_db_path(temp_dir))

        assert len(repository.list_recipes()) == len(RECIPES)
        assert len(repository.list_shopping_items()) == len(SHOPPING_ITEMS)
        assert len(repository.list_stores()) == len(STORES)


def test_local_repository_can_be_used_from_threads_and_recreated() -> None:
    with TemporaryDirectory() as temp_dir:
        db_path = _demo_db_path(temp_dir)
        repository = LocalRecipeRouteRepository(db_path)

        def use_existing_repository() -> int:
            return len(repository.list_recipes())

        def use_recreated_repository() -> int:
            return len(LocalRecipeRouteRepository(db_path).list_recipes())

        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(
                executor.map(
                    lambda fn: fn(),
                    [use_existing_repository, use_recreated_repository],
                )
            )

        assert results == [len(RECIPES), len(RECIPES)]


def test_route_sql_scales_aggregates_and_deducts_pantry() -> None:
    with TemporaryDirectory() as temp_dir:
        repository = LocalRecipeRouteRepository(_demo_db_path(temp_dir))
        repository.save_draft_trip(
            trip_id="trip-test",
            trip_name="Test shop",
            store_id="aldi-usual",
            recipes=[
                SelectedRecipe("tomato-pasta", 6.0),
                SelectedRecipe("chickpea-curry", 4.0),
            ],
            pantry=[
                PantryDeduction("garlic", 1.0, "clove"),
                PantryDeduction("basmati-rice", 300.0, "g"),
            ],
        )

        ingredients = {
            row["shopping_item_id"]: row
            for row in repository.get_ingredient_review("trip-test")
        }
        assert ingredients["garlic"]["required_quantity"] == 5.0
        assert ingredients["pasta"]["required_quantity"] == 600.0
        assert ingredients["onion"]["required_quantity"] == 2.5

        route = {
            row["shopping_item_id"]: row
            for row in repository.generate_route("trip-test")
        }
        assert route["garlic"]["quantity_to_buy"] == 4.0
        assert route["garlic"]["section_name"] == "Fresh Produce"
        assert "basmati-rice" not in route


def test_store_correction_moves_item_into_correct_route_section() -> None:
    with TemporaryDirectory() as temp_dir:
        db_path = _demo_db_path(temp_dir)
        repository = LocalRecipeRouteRepository(db_path)
        repository.save_draft_trip(
            trip_id="trip-correction",
            trip_name="Correction shop",
            store_id="aldi-usual",
            recipes=[
                SelectedRecipe("chicken-fajitas", 4.0),
                SelectedRecipe("tomato-pasta", 4.0),
                SelectedRecipe("chickpea-curry", 4.0),
            ],
            pantry=[],
        )

        before = {
            row["shopping_item_id"]: row
            for row in repository.generate_route("trip-correction")
        }
        assert before["coconut-milk"]["section_name"] == "Tins and Sauces"
        assert before["coconut-milk"]["walk_order"] == 50

        repository.update_store_item_location(
            store_id="aldi-usual",
            shopping_item_id="coconut-milk",
            section_id="world-foods",
        )
        after = {
            row["shopping_item_id"]: row
            for row in repository.generate_route("trip-correction")
        }

        assert after["coconut-milk"]["section_name"] == "World Foods"
        assert after["coconut-milk"]["walk_order"] == 60
        assert after["coconut-milk"]["assignment_source"] == "user_correction"
        assert after["coconut-milk"]["walk_order"] != before["coconut-milk"]["walk_order"]


def test_store_correction_persists_after_repository_recreation() -> None:
    with TemporaryDirectory() as temp_dir:
        db_path = _demo_db_path(temp_dir)
        repository = LocalRecipeRouteRepository(db_path)
        repository.save_draft_trip(
            trip_id="trip-persisted-correction",
            trip_name="Persisted correction shop",
            store_id="aldi-usual",
            recipes=[SelectedRecipe("chickpea-curry", 4.0)],
            pantry=[],
        )
        repository.update_store_item_location(
            store_id="aldi-usual",
            shopping_item_id="coconut-milk",
            section_id="world-foods",
        )

        recreated_repository = LocalRecipeRouteRepository(db_path)
        route = {
            row["shopping_item_id"]: row
            for row in recreated_repository.generate_route("trip-persisted-correction")
        }

        assert route["coconut-milk"]["section_name"] == "World Foods"
        assert route["coconut-milk"]["assignment_source"] == "user_correction"


def _demo_db_path(temp_dir: str) -> Path:
    return Path(temp_dir) / "reciperoute_demo.db"
