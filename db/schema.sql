-- PostgreSQL schema for Food Price & Nutrition Analytics

CREATE TABLE IF NOT EXISTS stores(
  store_id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  city TEXT,
  state TEXT
);

CREATE TABLE IF NOT EXISTS products(
  product_id SERIAL PRIMARY KEY,
  upc TEXT UNIQUE,
  name TEXT NOT NULL,
  brand TEXT,
  category TEXT
);

-- Price per standardized unit (e.g., per_100g)
CREATE TABLE IF NOT EXISTS prices(
  price_id BIGSERIAL PRIMARY KEY,
  product_id INT REFERENCES products(product_id) ON DELETE CASCADE,
  store_id INT REFERENCES stores(store_id) ON DELETE CASCADE,
  date DATE NOT NULL,
  unit_price NUMERIC(10,4) NOT NULL,
  unit TEXT NOT NULL,         -- 'per_100g', 'per_kg', 'per_unit'
  promo_flag BOOLEAN DEFAULT FALSE,
  UNIQUE(product_id, store_id, date, unit)
);

CREATE TABLE IF NOT EXISTS nutrition(
  product_id INT PRIMARY KEY REFERENCES products(product_id) ON DELETE CASCADE,
  calories NUMERIC,
  protein_g NUMERIC,
  fat_g NUMERIC,
  carbs_g NUMERIC,
  fiber_g NUMERIC,
  sugar_g NUMERIC,
  sodium_mg NUMERIC,
  source TEXT
);

CREATE INDEX IF NOT EXISTS idx_prices_prod_date ON prices(product_id, date);
CREATE INDEX IF NOT EXISTS idx_prices_store_date ON prices(store_id, date);
