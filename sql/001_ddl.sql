-- RecipeRoute Phase 1 Unity Catalog Delta setup.
-- Default Databricks Free Edition target: workspace.reciperoute.

CREATE SCHEMA IF NOT EXISTS workspace.reciperoute;

CREATE TABLE IF NOT EXISTS workspace.reciperoute.recipe (
  recipe_id STRING NOT NULL,
  recipe_name STRING NOT NULL,
  source_type STRING NOT NULL,
  source_url STRING,
  normalised_url STRING,
  base_servings DECIMAL(10,2) NOT NULL,
  created_at TIMESTAMP NOT NULL,
  updated_at TIMESTAMP NOT NULL
) USING DELTA;

CREATE TABLE IF NOT EXISTS workspace.reciperoute.shopping_item (
  shopping_item_id STRING NOT NULL,
  item_name STRING NOT NULL,
  default_section_name STRING NOT NULL,
  created_at TIMESTAMP NOT NULL
) USING DELTA;

CREATE TABLE IF NOT EXISTS workspace.reciperoute.recipe_ingredient (
  recipe_ingredient_id STRING NOT NULL,
  recipe_id STRING NOT NULL,
  shopping_item_id STRING NOT NULL,
  raw_description STRING NOT NULL,
  quantity DECIMAL(18,4) NOT NULL,
  unit STRING NOT NULL,
  created_at TIMESTAMP NOT NULL
) USING DELTA;

CREATE TABLE IF NOT EXISTS workspace.reciperoute.store (
  store_id STRING NOT NULL,
  store_name STRING NOT NULL,
  branch_name STRING NOT NULL,
  created_at TIMESTAMP NOT NULL
) USING DELTA;

CREATE TABLE IF NOT EXISTS workspace.reciperoute.store_section (
  store_id STRING NOT NULL,
  section_id STRING NOT NULL,
  section_name STRING NOT NULL,
  walk_order INT NOT NULL
) USING DELTA;

CREATE TABLE IF NOT EXISTS workspace.reciperoute.store_item_location (
  store_id STRING NOT NULL,
  shopping_item_id STRING NOT NULL,
  section_id STRING NOT NULL,
  assignment_source STRING NOT NULL,
  updated_at TIMESTAMP NOT NULL
) USING DELTA;

CREATE TABLE IF NOT EXISTS workspace.reciperoute.shopping_trip (
  trip_id STRING NOT NULL,
  trip_name STRING NOT NULL,
  store_id STRING NOT NULL,
  status STRING NOT NULL,
  created_at TIMESTAMP NOT NULL,
  updated_at TIMESTAMP NOT NULL
) USING DELTA;

CREATE TABLE IF NOT EXISTS workspace.reciperoute.shopping_trip_recipe (
  trip_id STRING NOT NULL,
  recipe_id STRING NOT NULL,
  requested_servings DECIMAL(10,2) NOT NULL
) USING DELTA;

CREATE TABLE IF NOT EXISTS workspace.reciperoute.shopping_trip_pantry (
  trip_id STRING NOT NULL,
  shopping_item_id STRING NOT NULL,
  quantity_available DECIMAL(18,4) NOT NULL,
  unit STRING NOT NULL
) USING DELTA;

CREATE TABLE IF NOT EXISTS workspace.reciperoute.shopping_trip_item (
  trip_id STRING NOT NULL,
  shopping_item_id STRING NOT NULL,
  item_name STRING NOT NULL,
  quantity_to_buy DECIMAL(18,4) NOT NULL,
  unit STRING NOT NULL,
  section_id STRING,
  section_name STRING NOT NULL,
  walk_order INT NOT NULL,
  checked_off BOOLEAN NOT NULL,
  generated_at TIMESTAMP NOT NULL
) USING DELTA;
