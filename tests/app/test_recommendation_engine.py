
import pandas as pd
import pytest

from src.inventory.recommendation_engine import (
    classify_demand_profile,
    get_product_store_recommendation,
)


# ============================================================
# TEST INVENTORY FIXTURE
# ============================================================

def create_inventory():
    """
    Create a test inventory record matching the actual
    RetailMind-360 inventory dataset schema.
    """

    return pd.DataFrame([
        {
            "product_id": "FOODS_1_001",
            "store_id": "CA_1",
            "forecast_rop": 19.0,
            "empirical_rop": 37.0,
            "hybrid_rop": 37.0,
            "reorder_point": 19.97,
            "avg_weekly_demand": 5.5,
            "std_weekly_demand": 3.79,
            "zero_sales_pct": 5.0,
            "demand_profile": "Frequent",
        }
    ])


# ============================================================
# HYBRID POLICY
# ============================================================

def test_hybrid_recommendation():

    result = get_product_store_recommendation(
        inventory_data=create_inventory(),
        product_id="FOODS_1_001",
        store_id="CA_1",
        on_hand=15,
        on_order=5,
        committed_stock=3,
        policy="hybrid",
    )

    assert result["inventory_position"] == 17
    assert result["reorder_point"] == 37
    assert result["recommended_reorder_quantity"] == 20
    assert result["reorder_required"] is True
    assert result["stock_status"] == "Below reorder point"
    assert result["demand_profile"] == "Frequent"


# ============================================================
# FORECAST POLICY
# ============================================================

def test_forecast_recommendation():

    result = get_product_store_recommendation(
        inventory_data=create_inventory(),
        product_id="FOODS_1_001",
        store_id="CA_1",
        on_hand=15,
        on_order=5,
        committed_stock=3,
        policy="forecast",
    )

    assert result["reorder_point"] == 19
    assert result["recommended_reorder_quantity"] == 2


# ============================================================
# HISTORICAL POLICY
# ============================================================

def test_historical_recommendation():

    result = get_product_store_recommendation(
        inventory_data=create_inventory(),
        product_id="FOODS_1_001",
        store_id="CA_1",
        on_hand=15,
        on_order=5,
        committed_stock=3,
        policy="historical",
    )

    assert result["reorder_point"] == 19.97
    assert result["recommended_reorder_quantity"] == 2.97


# ============================================================
# NO REORDER REQUIRED
# ============================================================

def test_no_reorder_required():

    result = get_product_store_recommendation(
        inventory_data=create_inventory(),
        product_id="FOODS_1_001",
        store_id="CA_1",
        on_hand=40,
        on_order=5,
        committed_stock=3,
        policy="hybrid",
    )

    assert result["inventory_position"] == 42
    assert result["reorder_required"] is False
    assert result["recommended_reorder_quantity"] == 0
    assert result["stock_status"] == "Above reorder point"


# ============================================================
# DEMAND PROFILE CLASSIFICATION
# ============================================================

@pytest.mark.parametrize(
    "zero_sales_pct, expected",
    [
        (5, "Frequent"),
        (20, "Occasional zero"),
        (40, "Intermittent"),
        (65, "Highly intermittent"),
    ],
)
def test_demand_profile_classification(
    zero_sales_pct,
    expected,
):

    assert classify_demand_profile(zero_sales_pct) == expected


# ============================================================
# DEMAND PROFILE FALLBACK
# ============================================================

def test_demand_profile_fallback():

    inventory = create_inventory().drop(
        columns=["demand_profile"]
    )

    result = get_product_store_recommendation(
        inventory_data=inventory,
        product_id="FOODS_1_001",
        store_id="CA_1",
        on_hand=15,
        on_order=5,
        committed_stock=3,
        policy="hybrid",
    )

    assert result["demand_profile"] == "Frequent"


# ============================================================
# INPUT VALIDATION
# ============================================================

def test_negative_inventory():

    with pytest.raises(ValueError):
        get_product_store_recommendation(
            inventory_data=create_inventory(),
            product_id="FOODS_1_001",
            store_id="CA_1",
            on_hand=-5,
            policy="hybrid",
        )


def test_invalid_committed_stock():

    with pytest.raises(ValueError):
        get_product_store_recommendation(
            inventory_data=create_inventory(),
            product_id="FOODS_1_001",
            store_id="CA_1",
            on_hand=5,
            on_order=2,
            committed_stock=10,
            policy="hybrid",
        )


def test_invalid_policy():

    with pytest.raises(ValueError):
        get_product_store_recommendation(
            inventory_data=create_inventory(),
            product_id="FOODS_1_001",
            store_id="CA_1",
            on_hand=15,
            policy="invalid",
        )


# ============================================================
# POLICY COMPARISON
# ============================================================

def test_policy_comparison():

    result = get_product_store_recommendation(
        inventory_data=create_inventory(),
        product_id="FOODS_1_001",
        store_id="CA_1",
        on_hand=15,
        on_order=5,
        committed_stock=3,
        policy="hybrid",
    )

    comparison = result["policy_comparison"]

    assert len(comparison) == 3

    policies = {
        item["policy"]: item
        for item in comparison
    }

    assert policies["hybrid"]["reorder_point"] == 37
    assert policies["forecast"]["reorder_point"] == 19
    assert policies["historical"]["reorder_point"] == 19.97


# ============================================================
# PRODUCT NOT FOUND
# ============================================================

def test_product_not_found():

    with pytest.raises(ValueError, match="No data found"):

        get_product_store_recommendation(
            inventory_data=create_inventory(),
            product_id="UNKNOWN_PRODUCT",
            store_id="CA_1",
            on_hand=15,
            policy="hybrid",
        )
