import os
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# --- Config ---
st.set_page_config(page_title="Food Price & Nutrition Analytics", layout="wide")
load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "fooddash")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")

engine = create_engine(f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}", pool_pre_ping=True)

@st.cache_data(ttl=600)
def load_data():
    with engine.begin() as con:
        stores = pd.read_sql(text("SELECT * FROM stores"), con)
        products = pd.read_sql(text("SELECT * FROM products"), con)
        prices = pd.read_sql(text("SELECT * FROM prices"), con)
        nutrition = pd.read_sql(text("SELECT * FROM nutrition"), con)
    df = (prices
          .merge(products, on="product_id")
          .merge(stores, on="store_id")
          .merge(nutrition, on="product_id", how="left"))
    return stores, products, df

def compute_metrics(df):
    # Example per-dollar metrics assuming unit_price is per_100g
    # We create a simple proxy: protein_g per $ = protein_g / unit_price
    df = df.copy()
    df["protein_per_dollar"] = df["protein_g"] / df["unit_price"]
    df["fiber_per_dollar"]   = df["fiber_g"] / df["unit_price"]
    df["sugar_per_dollar"]   = df["sugar_g"] / df["unit_price"]
    # Simple composite score
    df["nutri_score"] = 0.35*df["protein_per_dollar"] + 0.25*df["fiber_per_dollar"] - 0.2*df["sugar_per_dollar"]
    return df

def main():
    st.title("🥗 Food Price & Nutrition Analytics Dashboard")
    st.caption("Compare prices across stores, track a Healthy Basket Index, and explore nutrition-per-dollar metrics.")

    try:
        stores, products, df = load_data()
    except Exception as e:
        st.error(f"Database connection failed. Check your .env and DB setup.\n{e}")
        st.stop()

    df["date"] = pd.to_datetime(df["date"])
    df = compute_metrics(df)

    # --- Sidebar Filters ---
    store_opt = st.sidebar.multiselect("Stores", sorted(df["name_x"].unique()), default=sorted(df["name_x"].unique()))
    cat_opt = st.sidebar.multiselect("Categories", sorted(df["category"].dropna().unique()), default=None)
    date_range = st.sidebar.date_input("Date range", value=(df["date"].min(), df["date"].max()))

    f = (df["name_x"].isin(store_opt)) & (df["date"].between(pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])))
    if cat_opt:
        f &= df["category"].isin(cat_opt)
    dfx = df.loc[f].copy()

    tabs = st.tabs(["Overview", "Stores", "Products", "Baskets (Demo)"])

    # --- Overview ---
    with tabs[0]:
        col1, col2, col3 = st.columns(3)
        # Current HBI demo: average of 5 demo items last week vs prev week
        last_week = dfx["date"].max()
        prev_week = last_week - pd.Timedelta(days=7)
        hbi_now = dfx.loc[dfx["date"]==last_week, "unit_price"].mean()
        hbi_prev = dfx.loc[dfx["date"]==prev_week, "unit_price"].mean()
        hbi_change = ((hbi_now - hbi_prev)/hbi_prev*100) if pd.notna(hbi_prev) else np.nan

        col1.metric("Healthy Basket Index (demo)", f"{hbi_now:.2f} $/100g" if pd.notna(hbi_now) else "—",
                    f"{hbi_change:.1f}% WoW" if pd.notna(hbi_change) else "—")

        top_nutri = (dfx.groupby("name_y", as_index=False)["nutri_score"].mean()
                        .sort_values("nutri_score", ascending=False)
                        .head(5))
        col2.write("**Top Items by Nutri$ Score**")
        col2.dataframe(top_nutri, use_container_width=True)

        vol = (dfx.groupby(["category","date"], as_index=False)["unit_price"]
                  .mean()
                  .groupby("category")["unit_price"].std().sort_values(ascending=False).head(5))
        col3.write("**Most Volatile Categories (σ of $/100g)**")
        col3.dataframe(vol.rename("price_sigma"), use_container_width=True)

        st.subheader("Price Trends by Category")
        cat_trend = (dfx.groupby(["category","date"], as_index=False)["unit_price"].mean())
        if not cat_trend.empty:
            fig = px.line(cat_trend, x="date", y="unit_price", color="category")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No data for the selected filters.")

    # --- Stores ---
    with tabs[1]:
        st.subheader("Store Comparison")
        agg = (dfx.groupby(["name_x","category"], as_index=False)["unit_price"]
                  .median()
                  .rename(columns={"name_x":"store","unit_price":"median_price_per_100g"}))
        if not agg.empty:
            fig = px.bar(agg, x="category", y="median_price_per_100g", color="store", barmode="group")
            st.plotly_chart(fig, use_container_width=True)
        st.dataframe(agg, use_container_width=True)

    # --- Products ---
    with tabs[2]:
        st.subheader("Product Explorer")
        product_list = sorted(dfx["name_y"].dropna().unique())
        sel_prod = st.selectbox("Select a product", product_list)
        dfi = dfx[dfx["name_y"]==sel_prod].sort_values("date")
        if not dfi.empty:
            fig = px.line(dfi, x="date", y="unit_price", color="name_x", markers=True)
            st.plotly_chart(fig, use_container_width=True)
            st.write("Sample nutrition-per-$ metrics")
            st.dataframe(dfi[["date","name_x","nutri_score","protein_per_dollar","fiber_per_dollar"]].tail(20), use_container_width=True)
        else:
            st.info("No data for selected product.")

    # --- Baskets (Demo) ---
    with tabs[3]:
        st.subheader("Healthy Basket (Demo)")
        basket_items = ["Chicken Breast 1lb","Brown Rice 2lb","Broccoli 1lb"]
        st.write("Basket items:", ", ".join(basket_items))
        d_basket = dfx[dfx["name_y"].isin(basket_items)]
        basket = d_basket.groupby(["name_x","date"], as_index=False)["unit_price"].mean()
        if not basket.empty:
            fig = px.line(basket, x="date", y="unit_price", color="name_x", markers=True)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No basket data available.")

if __name__ == "__main__":
    main()
