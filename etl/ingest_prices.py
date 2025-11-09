# Placeholder price ingest (respect robots.txt / ToS if scraping)
import os, time, random, datetime as dt
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "fooddash")
DB_USER = os.getenv("DB_USER", "heeyaamin")
DB_PASSWORD = os.getenv("DB_PASSWORD", "ha22")

engine = create_engine(f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}", pool_pre_ping=True)

def insert_price(product_id, store_id, date, unit_price, unit="per_100g", promo_flag=False):
    with engine.begin() as con:
        con.execute(text("""
            INSERT INTO prices(product_id, store_id, date, unit_price, unit, promo_flag)
            VALUES (:product_id, :store_id, :date, :unit_price, :unit, :promo_flag)
            ON CONFLICT (product_id, store_id, date, unit) DO UPDATE SET
              unit_price = EXCLUDED.unit_price,
              promo_flag = EXCLUDED.promo_flag
        """), {
            "product_id": product_id, "store_id": store_id, "date": date,
            "unit_price": unit_price, "unit": unit, "promo_flag": promo_flag
        })

def main():
    # Demo generator: add latest week's prices with random drift
    with engine.begin() as con:
        products = pd.read_sql(text("SELECT product_id FROM products"), con)
        stores = pd.read_sql(text("SELECT store_id FROM stores"), con)

    date = dt.date.today()
    for pid in products.product_id:
        for sid in stores.store_id:
            price = round(random.uniform(0.6, 1.2), 4)
            insert_price(int(pid), int(sid), date, price, promo_flag=random.random()>0.85)
    print("Price ingest complete (demo).")


if __name__ == "__main__":
    main()



