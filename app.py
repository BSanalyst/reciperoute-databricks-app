from __future__ import annotations

from uuid import uuid4

import streamlit as st

from app.config import AppConfig
from app.db import DuplicateRecipeUrlError, RecipeRouteRepository, create_repository
from app.models import (
    PantryDeduction,
    RecipeIngredientInput,
    RecipeInput,
    SelectedRecipe,
    build_route_signature,
    normalise_recipe_url,
    route_needs_regeneration,
)


SOURCE_TYPES = ("manual", "family", "cookbook", "website")
UNIT_OPTIONS = ("g", "ml", "tin", "item", "clove", "pack")


@st.cache_resource
def get_repository(config: AppConfig) -> RecipeRouteRepository:
    return create_repository(config)


def main() -> None:
    st.set_page_config(page_title="RecipeRoute", layout="wide")
    config = AppConfig.from_env()

    st.title("RecipeRoute")
    st.caption(
        f"{config.schema_name}"
        + (" - local seeded demo" if config.use_local_demo else " - Databricks SQL")
    )

    config_error = config.configuration_error()
    if config_error:
        st.error(config_error)
        return

    repository = get_repository(config)
    try:
        recipes = repository.list_recipes()
        stores = repository.list_stores()
        shopping_items = repository.list_shopping_items()
    except RuntimeError as exc:
        st.error(str(exc))
        return

    if not recipes or not stores:
        st.error("RecipeRoute seed tables are empty. Run the DDL and seed SQL first.")
        return

    initialise_state(recipes, stores)

    tabs = st.tabs(
        [
            "Recipe Library and Meal Planner",
            "Ingredient Review",
            "Pantry Check",
            "Shopping Route",
            "Teach My Store",
        ]
    )

    with tabs[0]:
        render_recipe_library(repository, recipes, shopping_items)

    selected_recipes = selected_recipe_models()
    pantry_deductions = pantry_models()
    repository.save_draft_trip(
        st.session_state.trip_id,
        st.session_state.trip_name,
        st.session_state.store_id,
        selected_recipes,
        pantry_deductions,
    )

    with tabs[1]:
        render_ingredient_review(repository)

    ingredient_rows = repository.get_ingredient_review(st.session_state.trip_id)

    with tabs[2]:
        render_pantry_check(repository, ingredient_rows)

    repository.save_draft_trip(
        st.session_state.trip_id,
        st.session_state.trip_name,
        st.session_state.store_id,
        selected_recipe_models(),
        pantry_models(),
    )

    with tabs[3]:
        render_shopping_route(repository, stores)

    with tabs[4]:
        render_teach_store(repository, shopping_items)


def initialise_state(recipes: list[dict], stores: list[dict]) -> None:
    if "trip_id" not in st.session_state:
        st.session_state.trip_id = f"trip-{uuid4()}"
    if "trip_name" not in st.session_state:
        st.session_state.trip_name = "This week's shop"
    if "selected_recipe_ids" not in st.session_state:
        st.session_state.selected_recipe_ids = [
            recipe["recipe_id"] for recipe in recipes[:2]
        ]
    if "servings_by_recipe" not in st.session_state:
        st.session_state.servings_by_recipe = {
            recipe["recipe_id"]: float(recipe["base_servings"]) for recipe in recipes
        }
    if "store_id" not in st.session_state:
        st.session_state.store_id = stores[0]["store_id"]
    if "pantry_by_item_unit" not in st.session_state:
        st.session_state.pantry_by_item_unit = {}
    if "route_rows" not in st.session_state:
        st.session_state.route_rows = []
    if "route_signature" not in st.session_state:
        st.session_state.route_signature = None
    if "add_recipe_row_count" not in st.session_state:
        st.session_state.add_recipe_row_count = 1


def render_recipe_library(
    repository: RecipeRouteRepository,
    recipes: list[dict],
    shopping_items: list[dict],
) -> None:
    st.subheader("Recipe Library and Meal Planner")
    if st.session_state.get("recipe_save_message"):
        st.success(st.session_state.pop("recipe_save_message"))

    render_add_recipe(repository, shopping_items)

    recipe_names = {recipe["recipe_name"]: recipe["recipe_id"] for recipe in recipes}
    selected_names = [
        recipe["recipe_name"]
        for recipe in recipes
        if recipe["recipe_id"] in st.session_state.selected_recipe_ids
    ]
    selected_names = st.multiselect(
        "Recipes",
        options=list(recipe_names),
        default=selected_names,
    )
    st.session_state.selected_recipe_ids = [
        recipe_names[name] for name in selected_names
    ]

    st.text_input("Trip name", key="trip_name")

    recipe_lookup = {recipe["recipe_id"]: recipe for recipe in recipes}
    for recipe_id in st.session_state.selected_recipe_ids:
        recipe = recipe_lookup[recipe_id]
        default_servings = float(recipe["base_servings"])
        current_servings = st.session_state.servings_by_recipe.get(
            recipe_id, default_servings
        )
        st.session_state.servings_by_recipe[recipe_id] = st.number_input(
            f"{recipe['recipe_name']} servings",
            min_value=0.5,
            max_value=20.0,
            value=float(current_servings),
            step=0.5,
            key=f"servings_{recipe_id}",
        )

    st.dataframe(
        [
            {
                "Recipe": recipe["recipe_name"],
                "Source": recipe["source_type"],
                "Base servings": recipe["base_servings"],
            }
            for recipe in recipes
        ],
        hide_index=True,
        use_container_width=True,
    )


def render_add_recipe(
    repository: RecipeRouteRepository, shopping_items: list[dict]
) -> None:
    with st.expander("Add Recipe"):
        item_labels = {
            item["item_name"]: item["shopping_item_id"] for item in shopping_items
        }
        item_names = list(item_labels)

        recipe_name = st.text_input("Recipe name", key="add_recipe_name")
        source_type = st.selectbox(
            "Source type",
            options=SOURCE_TYPES,
            key="add_recipe_source_type",
        )
        source_url = None
        normalised_url = None
        duplicate_recipe = None
        if source_type == "website":
            source_url = st.text_input("Source URL", key="add_recipe_source_url")
            normalised_url = normalise_recipe_url(source_url)
            if normalised_url:
                duplicate_recipe = repository.find_recipe_by_normalised_url(
                    normalised_url
                )
                if duplicate_recipe:
                    st.warning(
                        "This website recipe is already saved as "
                        f"{duplicate_recipe['recipe_name']}."
                    )
                    if st.button("Use Existing Recipe", key="reuse_existing_recipe"):
                        add_recipe_to_trip(
                            duplicate_recipe["recipe_id"],
                            float(duplicate_recipe["base_servings"]),
                        )
                        st.session_state.recipe_save_message = (
                            f"Added {duplicate_recipe['recipe_name']} to this trip."
                        )
                        st.rerun()

        base_servings = st.number_input(
            "Base servings",
            min_value=0.5,
            max_value=20.0,
            value=4.0,
            step=0.5,
            key="add_recipe_base_servings",
        )

        row_count = st.number_input(
            "Ingredient rows",
            min_value=1,
            max_value=12,
            value=int(st.session_state.add_recipe_row_count),
            step=1,
            key="add_recipe_row_count_input",
        )
        st.session_state.add_recipe_row_count = int(row_count)

        ingredients = ingredient_inputs(item_names, item_labels)

        if st.button("Save Recipe", type="primary", key="save_added_recipe"):
            if not recipe_name.strip():
                st.warning("Enter a recipe name before saving.")
                return
            if duplicate_recipe:
                st.warning("Use the existing saved recipe or change the website URL.")
                return
            recipe_id = f"recipe-{uuid4()}"
            recipe = RecipeInput(
                recipe_id=recipe_id,
                recipe_name=recipe_name.strip(),
                source_type=source_type,
                source_url=source_url.strip() if source_url else None,
                normalised_url=normalised_url,
                base_servings=float(base_servings),
                ingredients=ingredients,
            )
            try:
                repository.save_recipe(recipe)
            except DuplicateRecipeUrlError as exc:
                st.warning(
                    "This website recipe is already saved as "
                    f"{exc.existing_recipe['recipe_name']}."
                )
                return

            add_recipe_to_trip(recipe_id, float(base_servings))
            st.session_state.recipe_save_message = f"Saved {recipe.recipe_name}."
            st.rerun()


def ingredient_inputs(
    item_names: list[str], item_labels: dict[str, str]
) -> list[RecipeIngredientInput]:
    ingredients: list[RecipeIngredientInput] = []
    for index in range(st.session_state.add_recipe_row_count):
        st.markdown(f"Ingredient {index + 1}")
        item_name = st.selectbox(
            "Shopping item",
            options=item_names,
            key=f"add_recipe_item_{index}",
        )
        quantity = st.number_input(
            "Quantity",
            min_value=0.01,
            max_value=10000.0,
            value=1.0,
            step=0.5,
            key=f"add_recipe_quantity_{index}",
        )
        unit = st.selectbox("Unit", options=UNIT_OPTIONS, key=f"add_recipe_unit_{index}")
        note = st.text_input(
            "Note or original description",
            key=f"add_recipe_note_{index}",
        )
        description = note.strip() or f"{format_quantity(quantity)} {unit} {item_name}"
        ingredients.append(
            RecipeIngredientInput(
                shopping_item_id=item_labels[item_name],
                quantity=float(quantity),
                unit=unit,
                raw_description=description,
            )
        )
    return ingredients


def add_recipe_to_trip(recipe_id: str, base_servings: float) -> None:
    if recipe_id not in st.session_state.selected_recipe_ids:
        st.session_state.selected_recipe_ids.append(recipe_id)
    st.session_state.servings_by_recipe[recipe_id] = base_servings


def render_ingredient_review(repository: RecipeRouteRepository) -> None:
    st.subheader("Ingredient Review")
    rows = repository.get_ingredient_review(st.session_state.trip_id)
    st.dataframe(
        [
            {
                "Item": row["item_name"],
                "Required": format_quantity(row["required_quantity"]),
                "Unit": row["unit"],
            }
            for row in rows
        ],
        hide_index=True,
        use_container_width=True,
    )


def render_pantry_check(
    repository: RecipeRouteRepository, ingredient_rows: list[dict]
) -> None:
    st.subheader("Pantry Check")
    for row in ingredient_rows:
        key = pantry_key(row["shopping_item_id"], row["unit"])
        current_value = min(
            float(st.session_state.pantry_by_item_unit.get(key, 0.0)),
            float(row["required_quantity"]),
        )
        st.session_state.pantry_by_item_unit[key] = st.number_input(
            f"{row['item_name']} already at home ({row['unit']})",
            min_value=0.0,
            max_value=float(row["required_quantity"]),
            value=current_value,
            step=quantity_step(row["unit"]),
            key=f"pantry_{key}",
        )

    repository.save_draft_trip(
        st.session_state.trip_id,
        st.session_state.trip_name,
        st.session_state.store_id,
        selected_recipe_models(),
        pantry_models(),
    )

    route_rows = repository.generate_route(st.session_state.trip_id)
    st.dataframe(
        [
            {
                "Item": row["item_name"],
                "Need": format_quantity(row["required_quantity"]),
                "At home": format_quantity(row["pantry_quantity"]),
                "To buy": format_quantity(row["quantity_to_buy"]),
                "Unit": row["unit"],
            }
            for row in route_rows
        ],
        hide_index=True,
        use_container_width=True,
    )


def render_shopping_route(
    repository: RecipeRouteRepository, stores: list[dict]
) -> None:
    st.subheader("Shopping Route")
    store_labels = {
        f"{store['store_name']} - {store['branch_name']}": store["store_id"]
        for store in stores
    }
    current_store_label = next(
        label
        for label, store_id in store_labels.items()
        if store_id == st.session_state.store_id
    )
    selected_store_label = st.selectbox(
        "Supermarket",
        options=list(store_labels),
        index=list(store_labels).index(current_store_label),
    )
    st.session_state.store_id = store_labels[selected_store_label]

    if st.button("Generate Shopping Route", type="primary"):
        repository.save_draft_trip(
            st.session_state.trip_id,
            st.session_state.trip_name,
            st.session_state.store_id,
            selected_recipe_models(),
            pantry_models(),
        )
        route_rows = repository.generate_route(st.session_state.trip_id)
        repository.save_route_snapshot(st.session_state.trip_id, route_rows)
        st.session_state.route_rows = route_rows
        st.session_state.route_signature = current_route_signature()

    route_rows = st.session_state.route_rows
    if route_needs_regeneration(
        route_rows,
        st.session_state.route_signature,
        current_route_signature(),
    ):
        st.warning("Shopping route needs regeneration after trip changes.")
        return
    display_route(route_rows)


def render_teach_store(
    repository: RecipeRouteRepository, shopping_items: list[dict]
) -> None:
    st.subheader("Teach My Store")
    st.info(
        "Demo correction: coconut milk starts in Tins and Sauces. "
        "Move it to World Foods, then the regenerated route uses the corrected section."
    )
    sections = repository.list_store_sections(st.session_state.store_id)
    item_labels = {item["item_name"]: item["shopping_item_id"] for item in shopping_items}
    default_item = (
        "Coconut milk" if "Coconut milk" in item_labels else next(iter(item_labels))
    )
    selected_item_label = st.selectbox(
        "Item",
        options=list(item_labels),
        index=list(item_labels).index(default_item),
    )
    selected_item_id = item_labels[selected_item_label]
    current_location = repository.get_item_location(
        st.session_state.store_id, selected_item_id
    )
    if current_location:
        st.metric("Current section", current_location["section_name"])

    section_labels = {
        section["section_name"]: section["section_id"] for section in sections
    }
    default_section = "World Foods" if "World Foods" in section_labels else next(
        iter(section_labels)
    )
    selected_section_label = st.selectbox(
        "Correct section",
        options=list(section_labels),
        index=list(section_labels).index(default_section),
    )

    if st.button("Save Store Correction", type="primary"):
        repository.update_store_item_location(
            st.session_state.store_id,
            selected_item_id,
            section_labels[selected_section_label],
        )
        repository.save_draft_trip(
            st.session_state.trip_id,
            st.session_state.trip_name,
            st.session_state.store_id,
            selected_recipe_models(),
            pantry_models(),
        )
        route_rows = repository.generate_route(st.session_state.trip_id)
        repository.save_route_snapshot(st.session_state.trip_id, route_rows)
        st.session_state.route_rows = route_rows
        st.session_state.route_signature = current_route_signature()
        st.success(f"{selected_item_label} moved to {selected_section_label}.")
        display_route(route_rows, key_prefix="teach_route")


def display_route(route_rows: list[dict], *, key_prefix: str = "shopping_route") -> None:
    if not route_rows:
        st.info("Select recipes, enter pantry deductions, then generate the route.")
        return

    for section_name, section_rows in grouped_by_section(route_rows):
        st.markdown(f"#### {section_name}")
        for row in section_rows:
            label = (
                f"{format_quantity(row['quantity_to_buy'])} "
                f"{row['unit']} - {row['item_name']}"
            )
            st.checkbox(label, key=route_checkbox_key(row, key_prefix))

    with st.expander("Route details"):
        st.dataframe(route_detail_rows(route_rows), hide_index=True, use_container_width=True)


def grouped_by_section(route_rows: list[dict]) -> list[tuple[str, list[dict]]]:
    groups: list[tuple[str, list[dict]]] = []
    for row in route_rows:
        if not groups or groups[-1][0] != row["section_name"]:
            groups.append((row["section_name"], []))
        groups[-1][1].append(row)
    return groups


def route_checkbox_key(row: dict, key_prefix: str) -> str:
    return (
        f"{key_prefix}_route_check_"
        f"{row['shopping_item_id']}_{row['unit']}_{row.get('section_id') or 'unmapped'}"
    )


def route_detail_rows(route_rows: list[dict]) -> list[dict]:
    return [
        {
            "Section": row["section_name"],
            "Item": row["item_name"],
            "To buy": format_quantity(row["quantity_to_buy"]),
            "Unit": row["unit"],
            "Source": row.get("assignment_source") or "unmapped",
        }
        for row in route_rows
    ]


def current_route_signature() -> tuple:
    return build_route_signature(
        selected_recipe_models(), pantry_models(), st.session_state.store_id
    )


def selected_recipe_models() -> list[SelectedRecipe]:
    return [
        SelectedRecipe(
            recipe_id=recipe_id,
            requested_servings=float(
                st.session_state.servings_by_recipe.get(recipe_id, 4.0)
            ),
        )
        for recipe_id in st.session_state.selected_recipe_ids
    ]


def pantry_models() -> list[PantryDeduction]:
    deductions: list[PantryDeduction] = []
    for key, quantity in st.session_state.pantry_by_item_unit.items():
        shopping_item_id, unit = key.split("::", maxsplit=1)
        deductions.append(
            PantryDeduction(
                shopping_item_id=shopping_item_id,
                unit=unit,
                quantity_available=float(quantity),
            )
        )
    return deductions


def pantry_key(shopping_item_id: str, unit: str) -> str:
    return f"{shopping_item_id}::{unit}"


def quantity_step(unit: str) -> float:
    return 50.0 if unit in {"g", "ml"} else 0.5


def format_quantity(value: object) -> str:
    numeric = float(value)
    if numeric.is_integer():
        return str(int(numeric))
    return f"{numeric:.2f}".rstrip("0").rstrip(".")


if __name__ == "__main__":
    main()
