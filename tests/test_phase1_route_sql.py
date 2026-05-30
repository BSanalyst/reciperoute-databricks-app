from __future__ import annotations

import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from app.config import AppConfig
from app.db import DuplicateRecipeUrlError, LocalRecipeRouteRepository
from app.models import (
    PantryDeduction,
    RecipeIngredientInput,
    RecipeInput,
    SelectedRecipe,
    build_route_signature,
    normalise_recipe_url,
    route_needs_regeneration,
)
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


def test_manual_recipe_can_be_saved_and_retrieved() -> None:
    with TemporaryDirectory() as temp_dir:
        repository = LocalRecipeRouteRepository(_demo_db_path(temp_dir))
        recipe = _manual_pasta_recipe("manual-pasta")

        repository.save_recipe(recipe)
        saved_recipe = repository.get_recipe("manual-pasta")

        assert saved_recipe is not None
        assert saved_recipe["recipe_name"] == "Manual pasta"
        assert saved_recipe["source_type"] == "manual"


def test_manual_recipe_ingredients_appear_in_calculation_outputs() -> None:
    with TemporaryDirectory() as temp_dir:
        repository = LocalRecipeRouteRepository(_demo_db_path(temp_dir))
        repository.save_recipe(_manual_pasta_recipe("manual-pasta"))
        repository.save_draft_trip(
            trip_id="trip-manual-review",
            trip_name="Manual recipe review",
            store_id="aldi-usual",
            recipes=[SelectedRecipe("manual-pasta", 4.0)],
            pantry=[],
        )

        ingredients = {
            row["shopping_item_id"]: row
            for row in repository.get_ingredient_review("trip-manual-review")
        }

        assert ingredients["pasta"]["required_quantity"] == 400.0
        assert ingredients["cheddar"]["required_quantity"] == 100.0


def test_manual_recipe_contributes_to_final_route() -> None:
    with TemporaryDirectory() as temp_dir:
        repository = LocalRecipeRouteRepository(_demo_db_path(temp_dir))
        repository.save_recipe(_manual_pasta_recipe("manual-pasta"))
        repository.save_draft_trip(
            trip_id="trip-manual-route",
            trip_name="Manual recipe route",
            store_id="aldi-usual",
            recipes=[
                SelectedRecipe("manual-pasta", 2.0),
                SelectedRecipe("chickpea-curry", 4.0),
            ],
            pantry=[],
        )

        route = {
            row["shopping_item_id"]: row
            for row in repository.generate_route("trip-manual-route")
        }

        assert route["pasta"]["quantity_to_buy"] == 200.0
        assert route["pasta"]["section_name"] == "Dry Goods"
        assert route["cheddar"]["quantity_to_buy"] == 50.0


def test_duplicate_normalised_website_urls_are_detected() -> None:
    with TemporaryDirectory() as temp_dir:
        repository = LocalRecipeRouteRepository(_demo_db_path(temp_dir))
        recipe = _manual_pasta_recipe(
            "website-pasta",
            source_type="website",
            source_url="HTTPS://Example.com/Recipe/?b=2&a=1#method",
        )
        repository.save_recipe(recipe)

        duplicate = repository.find_recipe_by_normalised_url(
            normalise_recipe_url("https://example.com/Recipe/?a=1&b=2")
        )
        assert duplicate is not None
        assert duplicate["recipe_id"] == "website-pasta"

        duplicate_recipe = _manual_pasta_recipe(
            "website-pasta-copy",
            source_type="website",
            source_url="https://example.com/Recipe/?a=1&b=2",
        )
        try:
            repository.save_recipe(duplicate_recipe)
        except DuplicateRecipeUrlError as exc:
            assert exc.existing_recipe["recipe_id"] == "website-pasta"
        else:
            raise AssertionError("Duplicate website URL was not detected.")


def test_changed_trip_inputs_mark_route_for_regeneration() -> None:
    saved_signature = build_route_signature(
        [SelectedRecipe("manual-pasta", 2.0)],
        [PantryDeduction("pasta", 50.0, "g")],
        "aldi-usual",
    )
    changed_servings = build_route_signature(
        [SelectedRecipe("manual-pasta", 4.0)],
        [PantryDeduction("pasta", 50.0, "g")],
        "aldi-usual",
    )
    changed_pantry = build_route_signature(
        [SelectedRecipe("manual-pasta", 2.0)],
        [PantryDeduction("pasta", 100.0, "g")],
        "aldi-usual",
    )
    changed_store = build_route_signature(
        [SelectedRecipe("manual-pasta", 2.0)],
        [PantryDeduction("pasta", 50.0, "g")],
        "other-store",
    )

    assert not route_needs_regeneration([], saved_signature, changed_servings)
    assert not route_needs_regeneration([{"item": "pasta"}], saved_signature, saved_signature)
    assert route_needs_regeneration([{"item": "pasta"}], saved_signature, changed_servings)
    assert route_needs_regeneration([{"item": "pasta"}], saved_signature, changed_pantry)
    assert route_needs_regeneration([{"item": "pasta"}], saved_signature, changed_store)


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


def _manual_pasta_recipe(
    recipe_id: str,
    *,
    source_type: str = "manual",
    source_url: str | None = None,
) -> RecipeInput:
    return RecipeInput(
        recipe_id=recipe_id,
        recipe_name="Manual pasta",
        source_type=source_type,
        source_url=source_url,
        normalised_url=normalise_recipe_url(source_url),
        base_servings=2.0,
        ingredients=[
            RecipeIngredientInput(
                shopping_item_id="pasta",
                quantity=200.0,
                unit="g",
                raw_description="200g pasta",
            ),
            RecipeIngredientInput(
                shopping_item_id="cheddar",
                quantity=50.0,
                unit="g",
                raw_description="50g cheddar",
            ),
        ],
    )
