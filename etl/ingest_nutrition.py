# Placeholder USDA/OpenFoodFacts nutrition ingest
import os, time, json
import pandas as pd
import requests
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "fooddash")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")
USDA_API_KEY = os.getenv("USDA_API_KEY", "")

engine = create_engine(f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}", pool_pre_ping=True)

def upsert_nutrition(rows: pd.DataFrame):
    with engine.begin() as con:
        for _, r in rows.iterrows():
            con.execute(text("""
                INSERT INTO nutrition(product_id, calories, protein_g, fat_g, carbs_g, fiber_g, sugar_g, sodium_mg, source)
                VALUES (:product_id,:calories,:protein_g,:fat_g,:carbs_g,:fiber_g,:sugar_g,:sodium_mg,:source)
                ON CONFLICT (product_id) DO UPDATE SET
                  calories=EXCLUDED.calories,
                  protein_g=EXCLUDED.protein_g,
                  fat_g=EXCLUDED.fat_g,
                  carbs_g=EXCLUDED.carbs_g,
                  fiber_g=EXCLUDED.fiber_g,
                  sugar_g=EXCLUDED.sugar_g,
                  sodium_mg=EXCLUDED.sodium_mg,
                  source=EXCLUDED.source
            """), r.to_dict())

def main():
    # Demo: read product names and mock some values; replace with USDA calls
    with engine.begin() as con:
        products = pd.read_sql(text("SELECT product_id, name FROM products"), con)
    demo = []
    for _, row in products.iterrows():
        demo.append({
            "product_id": int(row.product_id),
            "calories": 100, "protein_g": 5, "fat_g": 3, "carbs_g": 12,
            "fiber_g": 1, "sugar_g": 2, "sodium_mg": 50, "source": "demo"
        })
    df = pd.DataFrame(demo)
    upsert_nutrition(df)
    print("Nutrition ingestion complete (demo).")


if __name__ == "__main__":
    main()
