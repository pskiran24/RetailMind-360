
import math
import pandas as pd


# ============================================================
# DEMAND PROFILE CLASSIFICATION
# ============================================================

def classify_demand_profile(zero_sales_pct):
    """
    Classify demand using the percentage of zero-sales weeks.

    Thresholds:
        0-10%   : Frequent
        10-30%  : Occasional zero
        30-50%  : Intermittent
        >50%    : Highly intermittent
    """

    if zero_sales_pct is None or pd.isna(zero_sales_pct):
        return "Not classified"

    value = float(zero_sales_pct)

    if not math.isfinite(value) or value < 0 or value > 100:
        return "Not classified"

    if value <= 10:
        return "Frequent"
    elif value <= 30:
        return "Occasional zero"
    elif value <= 50:
        return "Intermittent"

    return "Highly intermittent"


# ============================================================
# INPUT VALIDATION
# ============================================================

def validate_inventory_inputs(on_hand, on_order, committed_stock):
    """
    Validate and normalize current inventory quantities.
    """

    values = {
        "On-hand inventory": on_hand,
        "On-order inventory": on_order,
        "Committed stock": committed_stock
    }

    normalized = {}

    for name, value in values.items():
        try:
            numeric_value = float(value)
        except (TypeError, ValueError):
            raise ValueError(f"{name} must be numeric.")

        if not math.isfinite(numeric_value):
            raise ValueError(f"{name} must be finite.")

        if numeric_value < 0:
            raise ValueError(f"{name} cannot be negative.")

        normalized[name] = numeric_value

    on_hand = normalized["On-hand inventory"]
    on_order = normalized["On-order inventory"]
    committed_stock = normalized["Committed stock"]

    if committed_stock > on_hand + on_order:
        raise ValueError(
            "Committed stock cannot exceed available "
            "on-hand plus on-order inventory."
        )

    return on_hand, on_order, committed_stock


# ============================================================
# MAIN RECOMMENDATION ENGINE
# ============================================================

def get_product_store_recommendation(
    inventory_data: pd.DataFrame,
    product_id: str,
    store_id: str,
    on_hand: float,
    on_order: float = 0,
    committed_stock: float = 0,
    policy: str = "hybrid"
):
    """
    Generate an inventory recommendation for one product-store pair.

    Inventory position:
        On-hand + On-order - Committed stock

    Reorder quantity:
        max(0, Reorder point - Inventory position)

    Historical policy uses the dataset's reorder_point column.
    Hybrid policy uses hybrid_rop.
    Forecast policy uses forecast_rop.

    The recommended quantity is a simple top-up to the selected
    reorder-point threshold, not an economic order quantity.
    """

    # --------------------------------------------------------
    # Validate and normalize inventory inputs
    # --------------------------------------------------------

    on_hand, on_order, committed_stock = validate_inventory_inputs(
        on_hand,
        on_order,
        committed_stock
    )

    # --------------------------------------------------------
    # Validate policy
    # --------------------------------------------------------

    policy = str(policy).strip().lower()

    policy_columns = {
        "hybrid": "hybrid_rop",
        "forecast": "forecast_rop",
        "historical": "reorder_point"
    }

    if policy not in policy_columns:
        raise ValueError(
            "Policy must be hybrid, forecast, or historical."
        )

    # --------------------------------------------------------
    # Validate input dataframe
    # --------------------------------------------------------

    if not isinstance(inventory_data, pd.DataFrame):
        raise TypeError(
            "inventory_data must be a pandas DataFrame."
        )

    required_columns = {
        "product_id",
        "store_id",
        "avg_weekly_demand",
        "hybrid_rop",
        "forecast_rop",
        "reorder_point"
    }

    missing_columns = (
        required_columns - set(inventory_data.columns)
    )

    if missing_columns:
        raise ValueError(
            f"Missing required inventory columns: {missing_columns}"
        )

    # --------------------------------------------------------
    # Find product-store record
    # --------------------------------------------------------

    record_data = inventory_data[
        (inventory_data["product_id"] == product_id)
        & (inventory_data["store_id"] == store_id)
    ]

    if record_data.empty:
        raise ValueError(
            f"No data found for {product_id} at {store_id}."
        )

    if len(record_data) > 1:
        raise ValueError(
            f"Multiple records found for {product_id} at {store_id}."
        )

    record = record_data.iloc[0]

    # --------------------------------------------------------
    # Validate demand statistics
    # --------------------------------------------------------

    try:
        avg_weekly_demand = float(
            record["avg_weekly_demand"]
        )
    except (TypeError, ValueError):
        raise ValueError(
            "Invalid average weekly demand."
        )

    if (
        not math.isfinite(avg_weekly_demand)
        or avg_weekly_demand < 0
    ):
        raise ValueError(
            "Average weekly demand must be finite and non-negative."
        )

    # --------------------------------------------------------
    # Demand profile
    # --------------------------------------------------------

    existing_profile = record.get("demand_profile")

    if (
        existing_profile is not None
        and not pd.isna(existing_profile)
        and str(existing_profile).strip()
        and str(existing_profile) != "Not classified"
    ):
        demand_profile = str(existing_profile)
    else:
        demand_profile = classify_demand_profile(
            record.get("zero_sales_pct")
        )

    # --------------------------------------------------------
    # Inventory position
    # --------------------------------------------------------

    inventory_position = (
        on_hand + on_order - committed_stock
    )

    # --------------------------------------------------------
    # Calculate all policy reorder points
    # --------------------------------------------------------

    policy_comparison = []

    for policy_name, column_name in policy_columns.items():

        try:
            reorder_point = float(record[column_name])
        except (TypeError, ValueError):
            raise ValueError(
                f"Invalid reorder point for policy: {policy_name}"
            )

        if (
            not math.isfinite(reorder_point)
            or reorder_point < 0
        ):
            raise ValueError(
                f"Reorder point for {policy_name} must be "
                "finite and non-negative."
            )

        reorder_quantity = max(
            0.0,
            reorder_point - inventory_position
        )

        reorder_required = (
            inventory_position <= reorder_point
        )

        policy_comparison.append({
            "policy": policy_name,
            "reorder_point": round(reorder_point, 2),
            "reorder_required": reorder_required,
            "recommended_reorder_quantity": round(
                reorder_quantity, 2
            )
        })

    # --------------------------------------------------------
    # Selected policy
    # --------------------------------------------------------

    selected_policy_result = next(
        item
        for item in policy_comparison
        if item["policy"] == policy
    )

    reorder_point = selected_policy_result["reorder_point"]

    reorder_quantity = selected_policy_result[
        "recommended_reorder_quantity"
    ]

    reorder_required = selected_policy_result[
        "reorder_required"
    ]

    # --------------------------------------------------------
    # Stock status
    # --------------------------------------------------------

    if inventory_position < reorder_point:
        stock_status = "Below reorder point"
    elif inventory_position == reorder_point:
        stock_status = "At reorder point"
    else:
        stock_status = "Above reorder point"

    # --------------------------------------------------------
    # Inventory coverage
    # --------------------------------------------------------

    if avg_weekly_demand > 0:
        inventory_cover_weeks = (
            inventory_position / avg_weekly_demand
        )
    else:
        inventory_cover_weeks = None

    # --------------------------------------------------------
    # Final result
    # --------------------------------------------------------

    return {
        "product_id": product_id,
        "store_id": store_id,
        "policy": policy,
        "demand_profile": demand_profile,
        "avg_weekly_demand": round(
            avg_weekly_demand, 2
        ),
        "on_hand": on_hand,
        "on_order": on_order,
        "committed_stock": committed_stock,
        "inventory_position": round(
            inventory_position, 2
        ),
        "reorder_point": reorder_point,
        "reorder_required": reorder_required,
        "stock_status": stock_status,
        "recommended_reorder_quantity": reorder_quantity,
        "inventory_cover_weeks": (
            round(inventory_cover_weeks, 2)
            if inventory_cover_weeks is not None
            else None
        ),
        "policy_comparison": policy_comparison
    }
