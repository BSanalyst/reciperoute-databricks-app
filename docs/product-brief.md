# RecipeRoute Product Brief

## Purpose

RecipeRoute is a personal family shopping assistant built in Databricks Free Edition.

It helps a household:

1. Save recipes that they enjoy.
2. Select recipes for an upcoming shopping trip.
3. Scale ingredients to the required servings.
4. Aggregate shared ingredients across meals.
5. Check what is already in the pantry, fridge or freezer.
6. Generate a final shopping list ordered according to the route through a chosen supermarket.
7. Correct item locations so future shopping routes improve.

This is not intended to be a public commercial product. It is a personal app that others in the Databricks Community can copy into their own environment and customise for their household and local stores.

## Primary User

Ben and his family.

## Community Value

The completed project will be shared as a reusable Databricks App template that Community members can adapt for their own:

- recipes;
- family serving sizes;
- pantry habits;
- local UK supermarket layouts.

## Core Product Promise

Paste or enter the meals you want to cook, check what you already own, and receive one personalised shopping list in the order you actually walk your store.

## Required MVP Features

### Screen 1: Recipe Library and Meal Planner

- View existing saved recipes.
- Manually create a recipe with:
  - recipe name;
  - base servings;
  - structured ingredient rows.
- Select saved recipes for a shopping trip.
- Specify required servings per selected recipe.
- Store optional website URLs for recipes already found online.
- Detect previously saved website recipes by normalised URL when URL support is later implemented.

### Screen 2: Ingredient Review

- Display scaled ingredients for selected meals.
- Combine ingredients only where their canonical shopping item and unit are compatible.
- Use seeded canonical shopping items in the MVP.
- Do not require AI or natural-language parsing.

### Screen 3: Pantry Check

- Display the aggregated ingredient requirements.
- Allow the user to enter quantities already owned.
- Calculate the remaining quantity to buy.
- This is a required MVP feature.

### Screen 4: Shopping Route

- Allow the user to select a configured store.
- Order required purchases according to that store's walking route.
- Display a clean mobile-friendly checklist.
- Save a final shopping list snapshot.

### Screen 5: Teach My Store

- Allow an item to be reassigned to a different store section.
- Save store-specific corrections.
- Use corrected locations on subsequently generated shopping routes.

## Explicitly Out of Scope for MVP

- Live recipe-page scraping as a required feature.
- External AI APIs.
- Genie.
- Lakeflow Jobs for interactive list generation.
- Live supermarket prices.
- Supermarket stock availability.
- Product pack-size optimisation.
- Nutrition planning.
- Public multi-user authentication.
- Full household pantry inventory management.

## Future Possibilities

- Optional recipe URL extraction after networking feasibility is proven.
- Optional assisted parsing of pasted ingredient text.
- Multiple UK supermarket layouts and branches.
- Food waste / leftover pack suggestions.
- Shopping history analytics.
- Optional natural-language querying over saved shopping history.
