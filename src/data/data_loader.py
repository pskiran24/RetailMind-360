
from pathlib import Path
import json
import joblib
import pandas as pd


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INVENTORY_DIR = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "inventory_optimization"
)

MODEL_DIR = (
    PROJECT_ROOT
    / "models"
    / "global_forecasting"
)


# --------------------------------------------------
# LOAD INVENTORY ARTIFACTS
# --------------------------------------------------

def load_hybrid_inventory():
    path = INVENTORY_DIR / "hybrid_inventory_policy.parquet"

    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

    df = pd.read_parquet(path)

    required = {
        "product_id",
        "store_id",
        "forecast_rop",
        "empirical_rop",
        "hybrid_rop"
    }

    missing = required - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    if df.duplicated(["product_id", "store_id"]).any():
        raise ValueError("Duplicate product-store combinations found.")

    return df


def load_demand_statistics():
    path = (
        INVENTORY_DIR
        / "product_store_demand_statistics.parquet"
    )

    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

    return pd.read_parquet(path)


def load_inventory_summary():
    path = INVENTORY_DIR / "hybrid_policy_summary.json"

    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

    with open(path, "r") as f:
        return json.load(f)


def load_model_config():
    path = MODEL_DIR / "preprocessing_config.joblib"

    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

    return joblib.load(path)


# --------------------------------------------------
# LOAD ALL REQUIRED ARTIFACTS
# --------------------------------------------------

def load_application_data():

    inventory = load_hybrid_inventory()
    demand_stats = load_demand_statistics()
    summary = load_inventory_summary()
    model_config = load_model_config()

    # Validate product-store key uniqueness
    if demand_stats.duplicated(
        ["product_id", "store_id"]
    ).any():
        raise ValueError(
            "Duplicate keys in demand statistics."
        )

    # Merge inventory policy with historical statistics
    inventory_data = inventory.merge(
        demand_stats,
        on=["product_id", "store_id"],
        how="left",
        validate="one_to_one",
        suffixes=("", "_stats")
    )

    if inventory_data["avg_weekly_demand"].isna().any():
        raise ValueError(
            "Some inventory recommendations have no demand statistics."
        )

    return {
        "inventory": inventory_data,
        "summary": summary,
        "model_config": model_config
    }
