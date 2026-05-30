# RecipeRoute Architecture Decisions

## Status

These decisions are agreed for the MVP. Do not change them during implementation without explicit review.

## Decision 1: Application Type

RecipeRoute will be implemented as a Streamlit Databricks App.

The app is the user-facing product. It supports recipe maintenance, meal planning, pantry checks, shopping-route generation and store corrections.

## Decision 2: Storage

Application data will be stored in Delta tables available through Unity Catalog.

The app will use Databricks SQL connectivity to read and write operational records.

## Decision 3: Processing Pattern

Shopping-route generation will use Databricks SQL queries executed interactively from the app.

The MVP must not trigger a Lakeflow Job when the user presses "Generate Shopping Route".

Reason:

- calculations are small and interactive;
- the user needs a responsive experience;
- job startup latency is inappropriate for this path.

## Decision 4: No Forced Medallion Architecture

RecipeRoute is an operational household app, not a batch analytics pipeline.

Do not force operational inputs into Bronze/Silver/Gold layers.

The application will use:

- operational Delta tables for recipes, trips, stores and pantry entries;
- SQL logic for derived shopping-route calculations;
- persisted final shopping-trip items when the user saves a route.

## Decision 5: Recipe Source of Truth

The approved recipe library is authoritative.

Recipes may originate from:

- manual structured entry;
- manually recorded website recipes;
- family recipes;
- cookbooks;
- future optional URL extraction.

A recipe is stored with base servings and base ingredient quantities. Weekly meal plans scale those approved values without altering the saved recipe.

## Decision 6: Manual Recipe Entry Is Required

Manual structured recipe entry is a guaranteed MVP capability.

The MVP must work even if:

- external URLs cannot be retrieved;
- no AI capability is available;
- no natural-language parser exists.

## Decision 7: URL Import Is Optional

Do not implement live URL fetching in Phase 1.

Later phases may test whether a Databricks App in Free Edition can retrieve selected public recipe pages. Until proven, URL extraction must not be part of the demonstrated core workflow.

## Decision 8: No External AI Dependency

Do not require Claude API, OpenAI API or any paid external service.

The Community should be able to copy and run the MVP in Databricks Free Edition without separate paid API dependencies.

## Decision 9: Canonical Shopping Items

For MVP, recipes use structured ingredients selected from or mapped to a seeded canonical shopping-item catalogue.

Initial demo data must include enough canonical items for the seeded recipes and store layout.

Unknown item parsing and semantic merging are not Phase 1 requirements.

## Decision 10: Pantry Model

Pantry checking is trip-specific.

The MVP stores what the user already has available for the current shopping trip. It does not attempt to maintain a live permanent inventory of the household cupboard.

## Decision 11: Store Learning

Each configured store has:

- ordered sections representing the walking route;
- item-to-section assignments;
- corrections saved by the user.

Corrections must affect later route generation.

## Decision 12: Deployment and Contest Story

The final project should demonstrate:

- a Databricks App interface;
- Delta-backed household data;
- SQL-powered scaling, aggregation, pantry deduction and store routing;
- one visible store correction improving the future route.

Do not add platform features simply to make the project appear more complex.
