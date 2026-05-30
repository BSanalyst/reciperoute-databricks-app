# RecipeRoute Repository Instructions

## Product Goal

Build RecipeRoute, a personal family shopping assistant designed for Databricks Free Edition.

The application converts approved saved recipes into one scaled, pantry-adjusted, aisle-ordered shopping route for a selected supermarket.

Read these documents before making architectural or feature changes:

- `docs/product-brief.md`
- `docs/architecture-decisions.md`
- `docs/data-model.md`
- `docs/build-plan.md`

## Non-Negotiable MVP Decisions

- Front end: Streamlit Databricks App.
- Persistence: Unity Catalog Delta tables.
- Interactive calculation engine: Databricks SQL Warehouse.
- Route generation must use SQL, not a Lakeflow Job.
- Manual structured recipe entry is required.
- Pantry check is required.
- Store correction / Teach My Store is required.
- URL fetching is not part of Phase 1.
- No external AI APIs.
- No Genie.
- No live prices.
- No authentication or public SaaS design.
- Do not impose Bronze/Silver/Gold schemas on this operational app.
- Do not materially expand scope without asking.

## Coding Principles

- Keep implementation straightforward and demoable.
- Prefer typed, small Python functions and readable SQL.
- Do not hide business calculations inside complex Streamlit callback logic.
- SQL should own serving scaling, aggregation, pantry deduction and route ordering.
- UI code should handle interaction and persistence requests.
- Use configuration for catalogue/schema/table references.
- Never commit credentials, warehouse IDs or tokens.
- Provide an `.env.example` only when local development requires configuration.
- Write tests for SQL/business logic wherever practical.

## Initial Implementation Boundaries

For Phase 1, use seeded, structured ingredient data. Do not implement:

- arbitrary ingredient text parsing;
- recipe webpage extraction;
- LLM integration;
- product pack sizing;
- supermarket APIs;
- app deployment automation.

## Databricks App Compatibility

The intended Databricks App entry point is `app.py` in the repository root with:

```yaml
command: ['streamlit', 'run', 'app.py']




