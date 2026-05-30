# RecipeRoute MVP Data Model

## Schema Convention

Use a configurable catalogue and schema.

For development examples, assume:

- catalogue: `workspace`
- schema: `reciperoute`

Do not hard-code these throughout the app. Store configuration centrally.

---

## Table: `recipe`

Stores one reusable approved household recipe.

| Column | Type | Purpose |
|---|---|---|
| recipe_id | STRING | Unique recipe identifier |
| recipe_name | STRING | Recipe display name |
| source_type | STRING | `manual`, `website`, `family`, `cookbook` |
| source_url | STRING | Optional original URL |
| normalised_url | STRING | Optional duplicate-check URL |
| base_servings | DECIMAL(10,2) | Servings represented by stored ingredients |
| created_at | TIMESTAMP | Creation timestamp |
| updated_at | TIMESTAMP | Last update timestamp |

---

## Table: `shopping_item`

Canonical items used for aggregation and routing.

| Column | Type | Purpose |
|---|---|---|
| shopping_item_id | STRING | Stable item key |
| item_name | STRING | Human-readable item label |
| default_section_name | STRING | Suggested category when no store override exists |
| created_at | TIMESTAMP | Creation timestamp |

---

## Table: `recipe_ingredient`

Stores base-scale approved recipe ingredients.

| Column | Type | Purpose |
|---|---|---|
| recipe_ingredient_id | STRING | Unique row identifier |
| recipe_id | STRING | Parent recipe |
| shopping_item_id | STRING | Canonical shopping item |
| raw_description | STRING | Original human-readable ingredient description |
| quantity | DECIMAL(18,4) | Base quantity |
| unit | STRING | Compatible aggregation unit such as `g`, `ml`, `tin`, `item`, `clove` |
| created_at | TIMESTAMP | Creation timestamp |

MVP rule: ingredients are manually entered in structured form. Do not implement arbitrary natural-language parsing in Phase 1.

---

## Table: `store`

Stores a configured supermarket or local branch.

| Column | Type | Purpose |
|---|---|---|
| store_id | STRING | Stable store identifier |
| store_name | STRING | Example: `Aldi` |
| branch_name | STRING | Example: `My usual Aldi` |
| created_at | TIMESTAMP | Creation timestamp |

---

## Table: `store_section`

Stores the walking route through a store.

| Column | Type | Purpose |
|---|---|---|
| store_id | STRING | Parent store |
| section_id | STRING | Stable section identifier |
| section_name | STRING | Human-readable section |
| walk_order | INT | Route order |

---

## Table: `store_item_location`

Stores the known location of an item within a specific store.

| Column | Type | Purpose |
|---|---|---|
| store_id | STRING | Parent store |
| shopping_item_id | STRING | Item placed in the store |
| section_id | STRING | Assigned store section |
| assignment_source | STRING | `seed` or `user_correction` |
| updated_at | TIMESTAMP | Last correction timestamp |

---

## Table: `shopping_trip`

Stores one planned family shop.

| Column | Type | Purpose |
|---|---|---|
| trip_id | STRING | Unique trip identifier |
| trip_name | STRING | Example: `Week starting 1 June` |
| store_id | STRING | Selected store |
| status | STRING | `draft`, `finalised`, `complete` |
| created_at | TIMESTAMP | Creation timestamp |
| updated_at | TIMESTAMP | Last update timestamp |

---

## Table: `shopping_trip_recipe`

Stores recipes selected for a trip and their requested servings.

| Column | Type | Purpose |
|---|---|---|
| trip_id | STRING | Parent shopping trip |
| recipe_id | STRING | Selected recipe |
| requested_servings | DECIMAL(10,2) | Servings required for this trip |

---

## Table: `shopping_trip_pantry`

Stores trip-specific pantry deductions.

| Column | Type | Purpose |
|---|---|---|
| trip_id | STRING | Parent shopping trip |
| shopping_item_id | STRING | Item already available |
| quantity_available | DECIMAL(18,4) | Quantity already owned |
| unit | STRING | Unit matching the ingredient requirement |

---

## Table: `shopping_trip_item`

Stores a final saved route/checklist snapshot.

| Column | Type | Purpose |
|---|---|---|
| trip_id | STRING | Parent trip |
| shopping_item_id | STRING | Required item |
| item_name | STRING | Human-readable label at generation time |
| quantity_to_buy | DECIMAL(18,4) | Final purchase amount |
| unit | STRING | Unit |
| section_id | STRING | Assigned section |
| section_name | STRING | Section label at generation time |
| walk_order | INT | Route ordering at generation time |
| checked_off | BOOLEAN | Checklist status |
| generated_at | TIMESTAMP | Time route was saved |

---

## Required SQL Route Calculation

The app must calculate a route using:

1. selected trip recipes;
2. recipe serving scale factor:
   `requested_servings / base_servings`;
3. base ingredient quantities multiplied by scale factor;
4. aggregation by canonical shopping item and compatible unit;
5. deduction of trip-specific pantry quantities;
6. exclusion of items where final quantity is zero or negative;
7. join to selected store item locations and section walking order;
8. ordering by walk order and item name.

Intermediate calculations may be CTEs or views. They must not be materialised as persistent MVP tables unless there is a demonstrated application reason.
