"""Seed data for the Phase 1 RecipeRoute vertical slice."""

from __future__ import annotations

from typing import Any


RECIPES: list[dict[str, Any]] = [
    {
        "recipe_id": "chicken-fajitas",
        "recipe_name": "Chicken fajitas",
        "source_type": "manual",
        "source_url": None,
        "normalised_url": None,
        "base_servings": 4.0,
    },
    {
        "recipe_id": "tomato-pasta",
        "recipe_name": "Tomato pasta bake",
        "source_type": "family",
        "source_url": None,
        "normalised_url": None,
        "base_servings": 4.0,
    },
    {
        "recipe_id": "chickpea-curry",
        "recipe_name": "Chickpea coconut curry",
        "source_type": "manual",
        "source_url": None,
        "normalised_url": None,
        "base_servings": 4.0,
    },
]


SHOPPING_ITEMS: list[dict[str, str]] = [
    {
        "shopping_item_id": "chicken-breast",
        "item_name": "Chicken breast",
        "default_section_name": "Meat & Fish",
    },
    {
        "shopping_item_id": "tortilla-wraps",
        "item_name": "Tortilla wraps",
        "default_section_name": "Bakery",
    },
    {
        "shopping_item_id": "bell-peppers",
        "item_name": "Bell peppers",
        "default_section_name": "Fresh Produce",
    },
    {
        "shopping_item_id": "onion",
        "item_name": "Onion",
        "default_section_name": "Fresh Produce",
    },
    {
        "shopping_item_id": "garlic",
        "item_name": "Garlic",
        "default_section_name": "Fresh Produce",
    },
    {
        "shopping_item_id": "fajita-seasoning",
        "item_name": "Fajita seasoning",
        "default_section_name": "Dry Goods",
    },
    {
        "shopping_item_id": "pasta",
        "item_name": "Pasta",
        "default_section_name": "Dry Goods",
    },
    {
        "shopping_item_id": "chopped-tomatoes",
        "item_name": "Chopped tomatoes",
        "default_section_name": "Tins and Sauces",
    },
    {
        "shopping_item_id": "cheddar",
        "item_name": "Cheddar",
        "default_section_name": "Dairy & Eggs",
    },
    {
        "shopping_item_id": "chickpeas",
        "item_name": "Chickpeas",
        "default_section_name": "Tins and Sauces",
    },
    {
        "shopping_item_id": "coconut-milk",
        "item_name": "Coconut milk",
        "default_section_name": "World Foods",
    },
    {
        "shopping_item_id": "basmati-rice",
        "item_name": "Basmati rice",
        "default_section_name": "Dry Goods",
    },
    {
        "shopping_item_id": "spinach",
        "item_name": "Spinach",
        "default_section_name": "Fresh Produce",
    },
    {
        "shopping_item_id": "curry-paste",
        "item_name": "Curry paste",
        "default_section_name": "Tins and Sauces",
    },
]


RECIPE_INGREDIENTS: list[dict[str, Any]] = [
    {
        "recipe_ingredient_id": "ri-fajitas-chicken",
        "recipe_id": "chicken-fajitas",
        "shopping_item_id": "chicken-breast",
        "raw_description": "500g chicken breast",
        "quantity": 500.0,
        "unit": "g",
    },
    {
        "recipe_ingredient_id": "ri-fajitas-wraps",
        "recipe_id": "chicken-fajitas",
        "shopping_item_id": "tortilla-wraps",
        "raw_description": "1 pack tortilla wraps",
        "quantity": 1.0,
        "unit": "pack",
    },
    {
        "recipe_ingredient_id": "ri-fajitas-peppers",
        "recipe_id": "chicken-fajitas",
        "shopping_item_id": "bell-peppers",
        "raw_description": "3 bell peppers",
        "quantity": 3.0,
        "unit": "item",
    },
    {
        "recipe_ingredient_id": "ri-fajitas-onion",
        "recipe_id": "chicken-fajitas",
        "shopping_item_id": "onion",
        "raw_description": "1 onion",
        "quantity": 1.0,
        "unit": "item",
    },
    {
        "recipe_ingredient_id": "ri-fajitas-garlic",
        "recipe_id": "chicken-fajitas",
        "shopping_item_id": "garlic",
        "raw_description": "2 garlic cloves",
        "quantity": 2.0,
        "unit": "clove",
    },
    {
        "recipe_ingredient_id": "ri-fajitas-seasoning",
        "recipe_id": "chicken-fajitas",
        "shopping_item_id": "fajita-seasoning",
        "raw_description": "1 sachet fajita seasoning",
        "quantity": 1.0,
        "unit": "pack",
    },
    {
        "recipe_ingredient_id": "ri-pasta-pasta",
        "recipe_id": "tomato-pasta",
        "shopping_item_id": "pasta",
        "raw_description": "400g pasta",
        "quantity": 400.0,
        "unit": "g",
    },
    {
        "recipe_ingredient_id": "ri-pasta-tomatoes",
        "recipe_id": "tomato-pasta",
        "shopping_item_id": "chopped-tomatoes",
        "raw_description": "2 tins chopped tomatoes",
        "quantity": 2.0,
        "unit": "tin",
    },
    {
        "recipe_ingredient_id": "ri-pasta-garlic",
        "recipe_id": "tomato-pasta",
        "shopping_item_id": "garlic",
        "raw_description": "2 garlic cloves",
        "quantity": 2.0,
        "unit": "clove",
    },
    {
        "recipe_ingredient_id": "ri-pasta-onion",
        "recipe_id": "tomato-pasta",
        "shopping_item_id": "onion",
        "raw_description": "1 onion",
        "quantity": 1.0,
        "unit": "item",
    },
    {
        "recipe_ingredient_id": "ri-pasta-cheddar",
        "recipe_id": "tomato-pasta",
        "shopping_item_id": "cheddar",
        "raw_description": "150g grated cheddar",
        "quantity": 150.0,
        "unit": "g",
    },
    {
        "recipe_ingredient_id": "ri-curry-chickpeas",
        "recipe_id": "chickpea-curry",
        "shopping_item_id": "chickpeas",
        "raw_description": "2 tins chickpeas",
        "quantity": 2.0,
        "unit": "tin",
    },
    {
        "recipe_ingredient_id": "ri-curry-coconut",
        "recipe_id": "chickpea-curry",
        "shopping_item_id": "coconut-milk",
        "raw_description": "1 tin coconut milk",
        "quantity": 1.0,
        "unit": "tin",
    },
    {
        "recipe_ingredient_id": "ri-curry-rice",
        "recipe_id": "chickpea-curry",
        "shopping_item_id": "basmati-rice",
        "raw_description": "300g basmati rice",
        "quantity": 300.0,
        "unit": "g",
    },
    {
        "recipe_ingredient_id": "ri-curry-spinach",
        "recipe_id": "chickpea-curry",
        "shopping_item_id": "spinach",
        "raw_description": "200g spinach",
        "quantity": 200.0,
        "unit": "g",
    },
    {
        "recipe_ingredient_id": "ri-curry-onion",
        "recipe_id": "chickpea-curry",
        "shopping_item_id": "onion",
        "raw_description": "1 onion",
        "quantity": 1.0,
        "unit": "item",
    },
    {
        "recipe_ingredient_id": "ri-curry-garlic",
        "recipe_id": "chickpea-curry",
        "shopping_item_id": "garlic",
        "raw_description": "2 garlic cloves",
        "quantity": 2.0,
        "unit": "clove",
    },
    {
        "recipe_ingredient_id": "ri-curry-paste",
        "recipe_id": "chickpea-curry",
        "shopping_item_id": "curry-paste",
        "raw_description": "80g curry paste",
        "quantity": 80.0,
        "unit": "g",
    },
]


STORES: list[dict[str, str]] = [
    {
        "store_id": "aldi-usual",
        "store_name": "Aldi",
        "branch_name": "My usual UK Aldi",
    }
]


STORE_SECTIONS: list[dict[str, Any]] = [
    {
        "store_id": "aldi-usual",
        "section_id": "fresh-produce",
        "section_name": "Fresh Produce",
        "walk_order": 10,
    },
    {
        "store_id": "aldi-usual",
        "section_id": "bakery",
        "section_name": "Bakery",
        "walk_order": 20,
    },
    {
        "store_id": "aldi-usual",
        "section_id": "meat-fish",
        "section_name": "Meat & Fish",
        "walk_order": 30,
    },
    {
        "store_id": "aldi-usual",
        "section_id": "dairy-eggs",
        "section_name": "Dairy & Eggs",
        "walk_order": 40,
    },
    {
        "store_id": "aldi-usual",
        "section_id": "tins-sauces",
        "section_name": "Tins and Sauces",
        "walk_order": 50,
    },
    {
        "store_id": "aldi-usual",
        "section_id": "world-foods",
        "section_name": "World Foods",
        "walk_order": 60,
    },
    {
        "store_id": "aldi-usual",
        "section_id": "dry-goods",
        "section_name": "Dry Goods",
        "walk_order": 70,
    },
    {
        "store_id": "aldi-usual",
        "section_id": "frozen",
        "section_name": "Frozen",
        "walk_order": 80,
    },
]


STORE_ITEM_LOCATIONS: list[dict[str, str]] = [
    {
        "store_id": "aldi-usual",
        "shopping_item_id": "bell-peppers",
        "section_id": "fresh-produce",
        "assignment_source": "seed",
    },
    {
        "store_id": "aldi-usual",
        "shopping_item_id": "onion",
        "section_id": "fresh-produce",
        "assignment_source": "seed",
    },
    {
        "store_id": "aldi-usual",
        "shopping_item_id": "spinach",
        "section_id": "fresh-produce",
        "assignment_source": "seed",
    },
    {
        "store_id": "aldi-usual",
        "shopping_item_id": "tortilla-wraps",
        "section_id": "bakery",
        "assignment_source": "seed",
    },
    {
        "store_id": "aldi-usual",
        "shopping_item_id": "chicken-breast",
        "section_id": "meat-fish",
        "assignment_source": "seed",
    },
    {
        "store_id": "aldi-usual",
        "shopping_item_id": "cheddar",
        "section_id": "dairy-eggs",
        "assignment_source": "seed",
    },
    {
        "store_id": "aldi-usual",
        "shopping_item_id": "chopped-tomatoes",
        "section_id": "tins-sauces",
        "assignment_source": "seed",
    },
    {
        "store_id": "aldi-usual",
        "shopping_item_id": "chickpeas",
        "section_id": "tins-sauces",
        "assignment_source": "seed",
    },
    {
        "store_id": "aldi-usual",
        "shopping_item_id": "coconut-milk",
        "section_id": "tins-sauces",
        "assignment_source": "seed",
    },
    {
        "store_id": "aldi-usual",
        "shopping_item_id": "curry-paste",
        "section_id": "tins-sauces",
        "assignment_source": "seed",
    },
    {
        "store_id": "aldi-usual",
        "shopping_item_id": "fajita-seasoning",
        "section_id": "dry-goods",
        "assignment_source": "seed",
    },
    {
        "store_id": "aldi-usual",
        "shopping_item_id": "pasta",
        "section_id": "dry-goods",
        "assignment_source": "seed",
    },
    {
        "store_id": "aldi-usual",
        "shopping_item_id": "basmati-rice",
        "section_id": "dry-goods",
        "assignment_source": "seed",
    },
    {
        "store_id": "aldi-usual",
        "shopping_item_id": "garlic",
        "section_id": "fresh-produce",
        "assignment_source": "seed",
    },
]
