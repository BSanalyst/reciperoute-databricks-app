-- RecipeRoute Phase 1 seed data.
-- Default Databricks Free Edition target: workspace.reciperoute.
-- Safe to rerun: known seed rows are removed and reinserted.
-- Coconut milk deliberately starts in Tins and Sauces for the Teach My Store demo.

DELETE FROM workspace.reciperoute.shopping_trip_item
WHERE trip_id IN ('demo-phase-1');

DELETE FROM workspace.reciperoute.shopping_trip_pantry
WHERE trip_id IN ('demo-phase-1');

DELETE FROM workspace.reciperoute.shopping_trip_recipe
WHERE trip_id IN ('demo-phase-1');

DELETE FROM workspace.reciperoute.shopping_trip
WHERE trip_id IN ('demo-phase-1');

DELETE FROM workspace.reciperoute.store_item_location
WHERE store_id = 'aldi-usual'
  AND shopping_item_id IN (
    'bell-peppers',
    'onion',
    'spinach',
    'tortilla-wraps',
    'chicken-breast',
    'cheddar',
    'chopped-tomatoes',
    'chickpeas',
    'coconut-milk',
    'curry-paste',
    'fajita-seasoning',
    'pasta',
    'basmati-rice',
    'garlic'
  );

DELETE FROM workspace.reciperoute.store_section
WHERE store_id = 'aldi-usual'
  AND section_id IN (
    'fresh-produce',
    'bakery',
    'meat-fish',
    'dairy-eggs',
    'tins-jars',
    'tins-sauces',
    'world-foods',
    'dry-goods',
    'frozen'
  );

DELETE FROM workspace.reciperoute.store
WHERE store_id = 'aldi-usual';

DELETE FROM workspace.reciperoute.recipe_ingredient
WHERE recipe_ingredient_id IN (
  'ri-fajitas-chicken',
  'ri-fajitas-wraps',
  'ri-fajitas-peppers',
  'ri-fajitas-onion',
  'ri-fajitas-garlic',
  'ri-fajitas-seasoning',
  'ri-pasta-pasta',
  'ri-pasta-tomatoes',
  'ri-pasta-garlic',
  'ri-pasta-onion',
  'ri-pasta-cheddar',
  'ri-curry-chickpeas',
  'ri-curry-coconut',
  'ri-curry-rice',
  'ri-curry-spinach',
  'ri-curry-onion',
  'ri-curry-garlic',
  'ri-curry-paste'
);

DELETE FROM workspace.reciperoute.recipe
WHERE recipe_id IN ('chicken-fajitas', 'tomato-pasta', 'chickpea-curry');

DELETE FROM workspace.reciperoute.shopping_item
WHERE shopping_item_id IN (
  'chicken-breast',
  'tortilla-wraps',
  'bell-peppers',
  'onion',
  'garlic',
  'fajita-seasoning',
  'pasta',
  'chopped-tomatoes',
  'cheddar',
  'chickpeas',
  'coconut-milk',
  'basmati-rice',
  'spinach',
  'curry-paste'
);

INSERT INTO workspace.reciperoute.recipe
  (recipe_id, recipe_name, source_type, source_url, normalised_url, base_servings, created_at, updated_at)
VALUES
  ('chicken-fajitas', 'Chicken fajitas', 'manual', NULL, NULL, 4.00, current_timestamp(), current_timestamp()),
  ('tomato-pasta', 'Tomato pasta bake', 'family', NULL, NULL, 4.00, current_timestamp(), current_timestamp()),
  ('chickpea-curry', 'Chickpea coconut curry', 'manual', NULL, NULL, 4.00, current_timestamp(), current_timestamp());

INSERT INTO workspace.reciperoute.shopping_item
  (shopping_item_id, item_name, default_section_name, created_at)
VALUES
  ('chicken-breast', 'Chicken breast', 'Meat & Fish', current_timestamp()),
  ('tortilla-wraps', 'Tortilla wraps', 'Bakery', current_timestamp()),
  ('bell-peppers', 'Bell peppers', 'Fresh Produce', current_timestamp()),
  ('onion', 'Onion', 'Fresh Produce', current_timestamp()),
  ('garlic', 'Garlic', 'Fresh Produce', current_timestamp()),
  ('fajita-seasoning', 'Fajita seasoning', 'Dry Goods', current_timestamp()),
  ('pasta', 'Pasta', 'Dry Goods', current_timestamp()),
  ('chopped-tomatoes', 'Chopped tomatoes', 'Tins and Sauces', current_timestamp()),
  ('cheddar', 'Cheddar', 'Dairy & Eggs', current_timestamp()),
  ('chickpeas', 'Chickpeas', 'Tins and Sauces', current_timestamp()),
  ('coconut-milk', 'Coconut milk', 'World Foods', current_timestamp()),
  ('basmati-rice', 'Basmati rice', 'Dry Goods', current_timestamp()),
  ('spinach', 'Spinach', 'Fresh Produce', current_timestamp()),
  ('curry-paste', 'Curry paste', 'Tins and Sauces', current_timestamp());

INSERT INTO workspace.reciperoute.recipe_ingredient
  (recipe_ingredient_id, recipe_id, shopping_item_id, raw_description, quantity, unit, created_at)
VALUES
  ('ri-fajitas-chicken', 'chicken-fajitas', 'chicken-breast', '500g chicken breast', 500.0000, 'g', current_timestamp()),
  ('ri-fajitas-wraps', 'chicken-fajitas', 'tortilla-wraps', '1 pack tortilla wraps', 1.0000, 'pack', current_timestamp()),
  ('ri-fajitas-peppers', 'chicken-fajitas', 'bell-peppers', '3 bell peppers', 3.0000, 'item', current_timestamp()),
  ('ri-fajitas-onion', 'chicken-fajitas', 'onion', '1 onion', 1.0000, 'item', current_timestamp()),
  ('ri-fajitas-garlic', 'chicken-fajitas', 'garlic', '2 garlic cloves', 2.0000, 'clove', current_timestamp()),
  ('ri-fajitas-seasoning', 'chicken-fajitas', 'fajita-seasoning', '1 sachet fajita seasoning', 1.0000, 'pack', current_timestamp()),
  ('ri-pasta-pasta', 'tomato-pasta', 'pasta', '400g pasta', 400.0000, 'g', current_timestamp()),
  ('ri-pasta-tomatoes', 'tomato-pasta', 'chopped-tomatoes', '2 tins chopped tomatoes', 2.0000, 'tin', current_timestamp()),
  ('ri-pasta-garlic', 'tomato-pasta', 'garlic', '2 garlic cloves', 2.0000, 'clove', current_timestamp()),
  ('ri-pasta-onion', 'tomato-pasta', 'onion', '1 onion', 1.0000, 'item', current_timestamp()),
  ('ri-pasta-cheddar', 'tomato-pasta', 'cheddar', '150g grated cheddar', 150.0000, 'g', current_timestamp()),
  ('ri-curry-chickpeas', 'chickpea-curry', 'chickpeas', '2 tins chickpeas', 2.0000, 'tin', current_timestamp()),
  ('ri-curry-coconut', 'chickpea-curry', 'coconut-milk', '1 tin coconut milk', 1.0000, 'tin', current_timestamp()),
  ('ri-curry-rice', 'chickpea-curry', 'basmati-rice', '300g basmati rice', 300.0000, 'g', current_timestamp()),
  ('ri-curry-spinach', 'chickpea-curry', 'spinach', '200g spinach', 200.0000, 'g', current_timestamp()),
  ('ri-curry-onion', 'chickpea-curry', 'onion', '1 onion', 1.0000, 'item', current_timestamp()),
  ('ri-curry-garlic', 'chickpea-curry', 'garlic', '2 garlic cloves', 2.0000, 'clove', current_timestamp()),
  ('ri-curry-paste', 'chickpea-curry', 'curry-paste', '80g curry paste', 80.0000, 'g', current_timestamp());

INSERT INTO workspace.reciperoute.store
  (store_id, store_name, branch_name, created_at)
VALUES
  ('aldi-usual', 'Aldi', 'My usual UK Aldi', current_timestamp());

INSERT INTO workspace.reciperoute.store_section
  (store_id, section_id, section_name, walk_order)
VALUES
  ('aldi-usual', 'fresh-produce', 'Fresh Produce', 10),
  ('aldi-usual', 'bakery', 'Bakery', 20),
  ('aldi-usual', 'meat-fish', 'Meat & Fish', 30),
  ('aldi-usual', 'dairy-eggs', 'Dairy & Eggs', 40),
  ('aldi-usual', 'tins-sauces', 'Tins and Sauces', 50),
  ('aldi-usual', 'world-foods', 'World Foods', 60),
  ('aldi-usual', 'dry-goods', 'Dry Goods', 70),
  ('aldi-usual', 'frozen', 'Frozen', 80);

INSERT INTO workspace.reciperoute.store_item_location
  (store_id, shopping_item_id, section_id, assignment_source, updated_at)
VALUES
  ('aldi-usual', 'bell-peppers', 'fresh-produce', 'seed', current_timestamp()),
  ('aldi-usual', 'onion', 'fresh-produce', 'seed', current_timestamp()),
  ('aldi-usual', 'spinach', 'fresh-produce', 'seed', current_timestamp()),
  ('aldi-usual', 'tortilla-wraps', 'bakery', 'seed', current_timestamp()),
  ('aldi-usual', 'chicken-breast', 'meat-fish', 'seed', current_timestamp()),
  ('aldi-usual', 'cheddar', 'dairy-eggs', 'seed', current_timestamp()),
  ('aldi-usual', 'chopped-tomatoes', 'tins-sauces', 'seed', current_timestamp()),
  ('aldi-usual', 'chickpeas', 'tins-sauces', 'seed', current_timestamp()),
  ('aldi-usual', 'coconut-milk', 'tins-sauces', 'seed', current_timestamp()),
  ('aldi-usual', 'curry-paste', 'tins-sauces', 'seed', current_timestamp()),
  ('aldi-usual', 'fajita-seasoning', 'dry-goods', 'seed', current_timestamp()),
  ('aldi-usual', 'pasta', 'dry-goods', 'seed', current_timestamp()),
  ('aldi-usual', 'basmati-rice', 'dry-goods', 'seed', current_timestamp()),
  ('aldi-usual', 'garlic', 'fresh-produce', 'seed', current_timestamp());
