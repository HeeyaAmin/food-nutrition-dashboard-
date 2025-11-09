# System Design

## Overview
- **Data sources**: Price feeds / APIs (or compliant scraping), USDA/OpenFoodFacts.
- **Storage**: PostgreSQL (Neon-compatible). Star-ish schema with `prices` fact table.
- **Compute**: Prefect for orchestration; Statsmodels/Prophet for forecasts.
- **App**: Streamlit with Plotly.

## ERD (textual)
stores (1)---(N) prices (N)---(1) products
products (1)---(1) nutrition
