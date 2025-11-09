-- db/seeds.sql
-- Safe to run multiple times.

-- 1) STORES
INSERT INTO stores (name, city, state) VALUES
  ('Store A', 'Bloomington', 'IN'),
  ('Store B', 'Bloomington', 'IN')
ON CONFLICT DO NOTHING;

-- 2) PRODUCTS
INSERT INTO products (upc, name, brand, category) VALUES
  ('0001111081200','Eggs Large 12ct','Generic','Dairy'),
  ('0001111082200','Whole Milk 1 Gallon','Generic','Dairy'),
  ('0001111083200','Chicken Breast 1lb','Generic','Meat'),
  ('0001111084200','Brown Rice 2lb','Generic','Grains'),
  ('0001111085200','Broccoli 1lb','Generic','Produce')
ON CONFLICT DO NOTHING;

-- 3) NUTRITION (per 100g)
-- Ensure each VALUES row has 8 numeric fields + 1 source, and map by product name to product_id.
WITH nutr(product_name, calories, protein_g, fat_g, carbs_g, fiber_g, sugar_g, sodium_mg, source) AS (
  VALUES
    ('Eggs Large 12ct',       155, 13.0, 11.0,  1.1, 0.0, 0.0, 124.0, 'seed'),
    ('Whole Milk 1 Gallon',    60,  3.2,  3.3,  4.8, 0.0, 5.0,  44.0, 'seed'),
    ('Chicken Breast 1lb',    165, 31.0,  3.6,  0.0, 0.0, 0.0,  74.0, 'seed'),
    ('Brown Rice 2lb',        111,  2.6,  0.9, 23.0, 1.8, 0.1,   5.0, 'seed'),
    ('Broccoli 1lb',           34,  2.8,  0.4,  7.0, 2.6, 1.7,  33.0, 'seed')
)
INSERT INTO nutrition (product_id, calories, protein_g, fat_g, carbs_g, fiber_g, sugar_g, sodium_mg, source)
SELECT p.product_id, n.calories, n.protein_g, n.fat_g, n.carbs_g, n.fiber_g, n.sugar_g, n.sodium_mg, n.source
FROM nutr n
JOIN products p ON p.name = n.product_name
ON CONFLICT (product_id) DO UPDATE
SET calories   = EXCLUDED.calories,
    protein_g  = EXCLUDED.protein_g,
    fat_g      = EXCLUDED.fat_g,
    carbs_g    = EXCLUDED.carbs_g,
    fiber_g    = EXCLUDED.fiber_g,
    sugar_g    = EXCLUDED.sugar_g,
    sodium_mg  = EXCLUDED.sodium_mg,
    source     = EXCLUDED.source;

-- 4) PRICES (per_100g)
-- Generate weekly history back ~20 weeks. Idempotent: avoids inserting rows that already exist.
WITH prods AS (
  SELECT product_id FROM products
),
st AS (
  SELECT store_id FROM stores
),
dates AS (
  SELECT generate_series(
           date_trunc('week', CURRENT_DATE) - INTERVAL '140 days',
           date_trunc('week', CURRENT_DATE),
           INTERVAL '7 days'
         )::date AS d
)
INSERT INTO prices (product_id, store_id, date, unit_price, unit, promo_flag)
SELECT
  p.product_id,
  s.store_id,
  d.d AS date,
  ROUND(((random()*0.5) + 0.5)::numeric, 4)::numeric(10,4) AS unit_price,  -- cast to numeric before rounding
  'per_100g'::text AS unit,
  (random() > 0.8) AS promo_flag
FROM prods p
CROSS JOIN st s
CROSS JOIN dates d
WHERE NOT EXISTS (
  SELECT 1 FROM prices pr
  WHERE pr.product_id = p.product_id
    AND pr.store_id   = s.store_id
    AND pr.date       = d.d
    AND pr.unit       = 'per_100g'
)
ON CONFLICT (product_id, store_id, date, unit) DO NOTHING;
