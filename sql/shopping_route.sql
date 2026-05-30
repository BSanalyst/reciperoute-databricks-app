WITH selected_trip AS (
  SELECT trip_id, store_id
  FROM ${shopping_trip}
  WHERE trip_id = ${trip_id}
),
selected_recipes AS (
  SELECT
    str.recipe_id,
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
),
pantry AS (
  SELECT
    shopping_item_id,
    unit,
    SUM(CAST(quantity_available AS DOUBLE)) AS quantity_available
  FROM ${shopping_trip_pantry}
  WHERE trip_id = ${trip_id}
  GROUP BY shopping_item_id, unit
),
remaining AS (
  SELECT
    scaled_ingredients.shopping_item_id,
    scaled_ingredients.unit,
    scaled_ingredients.required_quantity,
    COALESCE(pantry.quantity_available, 0) AS pantry_quantity,
    scaled_ingredients.required_quantity - COALESCE(pantry.quantity_available, 0) AS quantity_to_buy
  FROM scaled_ingredients
  LEFT JOIN pantry
    ON pantry.shopping_item_id = scaled_ingredients.shopping_item_id
   AND pantry.unit = scaled_ingredients.unit
)
SELECT
  remaining.shopping_item_id,
  si.item_name,
  ROUND(remaining.required_quantity, 2) AS required_quantity,
  ROUND(remaining.pantry_quantity, 2) AS pantry_quantity,
  ROUND(remaining.quantity_to_buy, 2) AS quantity_to_buy,
  remaining.unit,
  sil.section_id,
  COALESCE(ss.section_name, si.default_section_name, 'Unmapped') AS section_name,
  COALESCE(ss.walk_order, 9999) AS walk_order,
  sil.assignment_source
FROM remaining
INNER JOIN ${shopping_item} si
  ON si.shopping_item_id = remaining.shopping_item_id
CROSS JOIN selected_trip
LEFT JOIN ${store_item_location} sil
  ON sil.store_id = selected_trip.store_id
 AND sil.shopping_item_id = remaining.shopping_item_id
LEFT JOIN ${store_section} ss
  ON ss.store_id = selected_trip.store_id
 AND ss.section_id = sil.section_id
WHERE remaining.quantity_to_buy > 0
ORDER BY COALESCE(ss.walk_order, 9999), si.item_name, remaining.unit

