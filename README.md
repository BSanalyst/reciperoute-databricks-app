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

## Phase 1 Setup

The checked-in SQL setup targets the default Databricks Free Edition development
location:

```text
catalog: workspace
schema:  reciperoute
```

Run these files in a Databricks SQL Warehouse, in order:

1. `sql/001_ddl.sql`
2. `sql/002_seed.sql`

The seed script is safe to rerun. It removes and recreates only the known Phase 1
seed rows, including the configured Aldi store layout and recipe data. It does
not seed a shopping trip; trips are created by the app.

To use a different catalog or schema, copy the setup SQL and replace
`workspace.reciperoute` with your target location, then set matching app
environment variables:

```text
RECIPEROUTE_CATALOG=your_catalog
RECIPEROUTE_SCHEMA=your_schema
```

## Deploying the App

Databricks App mode uses Unity Catalog Delta tables through a Databricks SQL
Warehouse.

1. Run `sql/001_ddl.sql` and `sql/002_seed.sql` first.
2. Create or edit the Databricks App.
3. Add the SQL Warehouse as an App resource with key `sql-warehouse` and
   `Can use` permission. `app.yaml` exposes this resource as
   `DATABRICKS_WAREHOUSE_ID`.
4. Add the required Unity Catalog tables as App resources with suitable
   read/write permissions for `workspace.reciperoute`.
5. Deploy the App.

The deployed App uses Databricks App identity through the Databricks SDK and SQL
Connector. Do not configure personal access tokens, OAuth secrets, client
secrets, server hostnames or warehouse HTTP paths for deployed App mode.

[app.yaml](app.yaml) keeps only non-sensitive defaults plus the SQL Warehouse
resource reference:

```yaml
command: ['streamlit', 'run', 'app.py']
env:
  - name: DATABRICKS_WAREHOUSE_ID
    valueFrom: sql-warehouse
  - name: RECIPEROUTE_CATALOG
    value: workspace
  - name: RECIPEROUTE_SCHEMA
    value: reciperoute
```

## Running Locally

Local demo mode is in-memory SQLite and is only for local smoke tests. It must be
enabled explicitly:

```powershell
$env:RECIPEROUTE_LOCAL_DEMO = 'true'
streamlit run app.py
```

Without `RECIPEROUTE_LOCAL_DEMO=true`, missing Databricks SQL configuration is
shown as an app configuration error rather than silently falling back to local
mode.

## Current Status

Phase 1 vertical slice implemented for the seeded demo journey:

```text
Seeded recipes
  → select servings
  → pantry deduction
  → choose store
  → generate shopping route
  → correct coconut milk from Tins and Sauces to World Foods
  → regenerate an improved route
