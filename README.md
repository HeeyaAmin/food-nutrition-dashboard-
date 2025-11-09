# Food Price & Nutrition Analytics Dashboard (Streamlit)

An end-to-end, resume-ready project showcasing **Python development**, **data analysis**, and **data science** skills using **Streamlit** + **PostgreSQL** + **Prefect**.

## Quick Start

1. Create and populate the database:
   ```bash
   createdb fooddash
   psql -d fooddash -f db/schema.sql
   psql -d fooddash -f db/seeds.sql
   ```

2. Set environment variables (copy `.env.example` to `.env` and edit):
   ```bash
   cp .env.example .env
   ```

3. (Optional) Create a virtualenv and install requirements:
   ```bash
   python -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   ```

4. Run ingest (optional placeholder):
   ```bash
   python etl/ingest_nutrition.py
   python etl/ingest_prices.py
   ```

5. Launch the app:
   ```bash
   streamlit run app/streamlit_app.py
   ```

## Features
- Multi-store price tracking for common food items
- Nutrition-per-dollar metrics (e.g., protein/$, fiber/$)
- Healthy Basket Index (HBI) with WoW/MoM changes
- Forecast stubs (Prophet/SARIMAX) with rolling backtest hooks
- Automated pipelines via Prefect (scheduled locally or with GitHub Actions)

## Stack
- **Streamlit**, **Plotly**, **Pandas**
- **PostgreSQL** (Neon/ElephantSQL friendly)
- **SQLAlchemy** for queries
- **Prefect** for scheduling
- **Statsmodels/Prophet** for forecasting

---

*Generated: 2025-09-29*
