# RecipeRoute

RecipeRoute is a personal family shopping assistant built for Databricks Free Edition.

It turns reusable saved recipes into one scaled, pantry-adjusted and aisle-ordered shopping route tailored to the supermarket layout you actually use.

## The Household Problem

Finding recipes is easy. Planning the shop is not.

For several meals, I normally need to:

1. Work out how many portions my family needs.
2. Scale each recipe's ingredients.
3. Combine duplicate ingredients across meals.
4. Check the pantry, fridge and freezer.
5. Rewrite the final list into the order I walk the supermarket.

RecipeRoute is designed to handle that workflow in one personal Databricks App.

## MVP User Journey

1. Choose saved recipes for an upcoming shop.
2. Set the required servings for each meal.
3. Aggregate ingredient requirements.
4. Remove or reduce items already available at home.
5. Select a configured supermarket route.
6. Generate an aisle-ordered shopping checklist.
7. Correct misplaced items so future routes improve.

## MVP Technology Decisions

- User interface: Streamlit Databricks App
- Storage: Delta tables in Unity Catalog
- Interactive processing: Databricks SQL Warehouse
- Shopping-list calculations: SQL-based scaling, aggregation, pantry deduction and route ordering
- Manual recipe entry: required
- Store correction learning: required

## Deliberately Excluded from the MVP

- Live recipe website scraping
- External AI APIs
- Live supermarket pricing
- Product stock availability
- Lakeflow Jobs for interactive route generation
- Genie
- Public user accounts

## Documentation

- [Product Brief](docs/product-brief.md)
- [Architecture Decisions](docs/architecture-decisions.md)
- [Data Model](docs/data-model.md)
- [Build Plan](docs/build-plan.md)

## Current Status

Product definition complete. The next stage is implementing the first working vertical slice:

```text
Seeded recipes
  → select servings
  → pantry deduction
  → choose store
  → generate shopping route
  → correct one aisle assignment
  → regenerate an improved route
