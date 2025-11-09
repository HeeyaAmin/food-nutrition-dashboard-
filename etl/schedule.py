from prefect import flow, task
import subprocess, sys

@task
def ingest_nutrition():
    return subprocess.run([sys.executable, "etl/ingest_nutrition.py"], check=True).returncode

@task
def ingest_prices():
    return subprocess.run([sys.executable, "etl/ingest_prices.py"], check=True).returncode

@flow(name="fooddash-weekly-pipeline")
def weekly_pipeline():
    ingest_nutrition()
    ingest_prices()

if __name__ == "__main__":
    weekly_pipeline()
