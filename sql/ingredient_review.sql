WITH selected_recipes AS (
  SELECT
    str.recipe_id,
    r.recipe_name,
    CAST(str.requested_servings AS DOUBLE) / CAST(r.base_servings AS DOUBLE) AS scale_factor
  FROM ${shopping_trip_recipe} str
  INNER JOIN ${recipe} r
    ON r.recipe_id = str.recipe_id
  WHERE str.trip_id = ${trip_id}
),
scaled_ingredients AS (
  SELECT
    ri.shopping_item_id,
    ri.unit,
    SUM(CAST(ri.quantity AS DOUBLE) * sr.scale_factor) AS required_quantity
  FROM selected_recipes sr
  INNER JOIN ${recipe_ingredient} ri
    ON ri.recipe_id = sr.recipe_id
  GROUP BY ri.shopping_item_id, ri.unit
)
SELECT
  scaled_ingredients.shopping_item_id,
  si.item_name,
  ROUND(scaled_ingredients.required_quantity, 2) AS required_quantity,
  scaled_ingredients.unit
FROM scaled_ingredients
INNER JOIN ${shopping_item} si
  ON si.shopping_item_id = scaled_ingredients.shopping_item_id
ORDER BY si.item_name, scaled_ingredients.unit

