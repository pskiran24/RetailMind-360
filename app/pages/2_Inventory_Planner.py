
import sys
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st


# ============================================================
# RETAILMIND-360 | INVENTORY PLANNER DESIGN SYSTEM
# ============================================================

st.markdown(
    """
    <style>
    .block-container {max-width:1450px;padding-top:1.8rem;padding-bottom:3rem;}
    .inventory-intro {color:#64748B;font-size:.98rem;margin-top:-.45rem;margin-bottom:1.3rem;}
    div[data-testid="stMetric"] {
        background:#FFFFFF;border:1px solid #E5EAF1;border-radius:14px;
        padding:17px 19px;box-shadow:0 3px 10px rgba(20,43,69,.045);min-height:108px;
    }
    div[data-testid="stMetricLabel"] {color:#64748B;font-size:.84rem;font-weight:600;}
    div[data-testid="stMetricValue"] {color:#142B45;font-weight:750;}
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background:#FFFFFF;border:1px solid #E5EAF1;border-radius:14px;
    }
    div[data-testid="stPlotlyChart"],div[data-testid="stVegaLiteChart"] {
        background:#FFFFFF;border:1px solid #E5EAF1;border-radius:14px;padding:9px;
    }
    div[data-testid="stDataFrame"] {border:1px solid #E5EAF1;border-radius:11px;overflow:hidden;}
    details[data-testid="stExpander"] {background:#FFFFFF;border:1px solid #E5EAF1;border-radius:12px;}
    div.stButton > button {border-radius:9px;font-weight:650;min-height:42px;}
    div.stButton > button[kind="primary"] {background:#1D5D91;border-color:#1D5D91;color:#FFFFFF;}
    div.stButton > button[kind="primary"]:hover {background:#174A75;border-color:#174A75;}
    hr {border-color:#E4EAF1;margin-top:1.4rem;margin-bottom:1.4rem;}
    section[data-testid="stSidebar"] {background:#F3EBDD;}
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
    section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {color:#26384A;}
    @media(max-width:768px){.block-container{padding:1rem;}}
    </style>
    """,
    unsafe_allow_html=True
)



# ============================================================
# 1. PROJECT IMPORTS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data.data_loader import load_application_data
from src.inventory.recommendation_engine import (
    classify_demand_profile,
    get_product_store_recommendation,
)


# ============================================================
# 2. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Inventory Planner | RetailMind-360",
    page_icon="📦",
    layout="wide",
)

st.title("📦 Inventory Planner")

st.markdown(
    '<div class="inventory-intro">'
    'Evaluate product-store stock positions, compare reorder policies, '
    'and generate demand-informed replenishment recommendations.'
    '</div>',
    unsafe_allow_html=True
)


# ============================================================
# 3. LOAD APPLICATION DATA
# ============================================================

@st.cache_data
def get_application_data():
    return load_application_data()


try:
    application_data = get_application_data()
    inventory_data = application_data["inventory"]

except Exception as e:
    st.error(f"Unable to load application data: {e}")
    st.stop()


# ============================================================
# 4. SIDEBAR INFORMATION
# ============================================================

st.sidebar.subheader("Inventory data")

st.sidebar.caption(
    "Available product-store combinations in the planning dataset."
)

st.sidebar.metric(
    "Product-store combinations",
    f"{len(inventory_data):,}",
)

st.sidebar.metric(
    "Unique products",
    f"{inventory_data['product_id'].nunique():,}",
)

st.sidebar.metric(
    "Stores",
    f"{inventory_data['store_id'].nunique():,}",
)

st.sidebar.divider()

st.sidebar.caption(
    "Select a product and store, enter the current stock "
    "position, and generate a replenishment recommendation."
)


# ============================================================
# 5. PRODUCT AND STORE SELECTION
# ============================================================

st.header("Select Product and Store")
st.caption("Choose the product-store combination you want to evaluate.")

col1, col2 = st.columns(2)

with col1:
    product_list = sorted(
        inventory_data["product_id"].dropna().unique().tolist()
    )

    selected_product = st.selectbox(
        "Product",
        options=product_list,
        help="Search for a product using its product ID.",
    )

with col2:
    store_list = sorted(
        inventory_data.loc[
            inventory_data["product_id"] == selected_product,
            "store_id",
        ].dropna().unique().tolist()
    )

    selected_store = st.selectbox(
        "Store",
        options=store_list,
    )


# ============================================================
# 6. SELECTED PRODUCT INFORMATION
# ============================================================

selected_record = inventory_data[
    (inventory_data["product_id"] == selected_product)
    & (inventory_data["store_id"] == selected_store)
].iloc[0]

st.divider()
st.header("Demand and Product Information")
st.caption("Historical demand characteristics for the selected product and store.")

info_col1, info_col2, info_col3, info_col4 = st.columns(4)

info_col1.metric(
    "Average Weekly Demand",
    f'{selected_record["avg_weekly_demand"]:.2f} units',
)

info_col2.metric(
    "Weekly Demand Std. Dev.",
    f'{selected_record["std_weekly_demand"]:.2f} units',
)

info_col3.metric(
    "Zero-Sales Percentage",
    f'{selected_record["zero_sales_pct"]:.2f}%',
)

info_col4.metric(
    "Hybrid Reorder Point",
    f'{selected_record["hybrid_rop"]:.2f} units',
)

demand_profile = classify_demand_profile(
    selected_record.get("zero_sales_pct")
)

st.info(
    f"Demand profile for {selected_product} at "
    f"{selected_store}: **{demand_profile}**"
)


# ============================================================
# 7. INVENTORY INPUTS
# ============================================================

st.divider()
st.header("Current Inventory Position")

st.caption(
    "Enter the current quantities for the selected product-store pair."
)

col1, col2, col3 = st.columns(3)

with col1:
    on_hand = st.number_input(
        "On-hand inventory (units)",
        min_value=0,
        value=15,
        step=1,
        help="Physical inventory currently available.",
    )

with col2:
    on_order = st.number_input(
        "On-order inventory (units)",
        min_value=0,
        value=5,
        step=1,
        help="Inventory ordered but not yet received.",
    )

with col3:
    committed_stock = st.number_input(
        "Committed stock (units)",
        min_value=0,
        value=3,
        step=1,
        help="Inventory already committed to customer orders.",
    )


# ============================================================
# 8. LIVE INVENTORY POSITION
# ============================================================

inventory_position_preview = (
    on_hand + on_order - committed_stock
)

st.subheader("Current Inventory Position")

preview_col1, preview_col2 = st.columns(2)

preview_col1.metric(
    "Inventory Position",
    f"{inventory_position_preview:,.0f} units",
)

preview_col2.metric(
    "Hybrid Reorder Point",
    f'{selected_record["hybrid_rop"]:,.0f} units',
)

st.caption(
    "Inventory position = On-hand + On-order − Committed stock."
)


# ============================================================
# 9. POLICY SELECTION
# ============================================================

st.divider()
st.header("Inventory Policy")
st.caption("Choose the reorder-point policy to use for this recommendation.")

policy_options = {
    "Hybrid Policy": "hybrid",
    "Forecast-informed Policy": "forecast",
    "Historical Demand Policy": "historical",
}

selected_policy_label = st.selectbox(
    "Choose reorder-point policy",
    options=list(policy_options.keys()),
    index=0,
)

selected_policy = policy_options[selected_policy_label]


# ============================================================
# 10. GENERATE RECOMMENDATION
# ============================================================

st.divider()

generate_button = st.button(
    "Generate Inventory Recommendation",
    type="primary",
    use_container_width=True,
)

current_signature = (
    selected_product,
    selected_store,
    float(on_hand),
    float(on_order),
    float(committed_stock),
    selected_policy,
)

if generate_button:
    try:
        result = get_product_store_recommendation(
            inventory_data=inventory_data,
            product_id=selected_product,
            store_id=selected_store,
            on_hand=on_hand,
            on_order=on_order,
            committed_stock=committed_stock,
            policy=selected_policy,
        )

        st.session_state["inventory_result"] = result
        st.session_state["inventory_signature"] = current_signature

    except Exception as e:
        st.error(f"Unable to generate recommendation: {e}")

        st.session_state.pop("inventory_result", None)
        st.session_state.pop("inventory_signature", None)


# ============================================================
# 11. DISPLAY RECOMMENDATION
# ============================================================

saved_result = st.session_state.get("inventory_result")
saved_signature = st.session_state.get("inventory_signature")

if (
    saved_result is not None
    and saved_signature == current_signature
):
    result = saved_result

    st.divider()
    st.header("Replenishment Recommendation")

    result_col1, result_col2, result_col3, result_col4 = (
        st.columns(4)
    )

    result_col1.metric(
        "Inventory Position",
        f'{result["inventory_position"]:.0f} units',
    )

    result_col2.metric(
        "Reorder Point",
        f'{result["reorder_point"]:.2f} units',
    )

    result_col3.metric(
        "Recommended Reorder",
        f'{result["recommended_reorder_quantity"]:.2f} units',
    )

    result_col4.metric(
        "Inventory Cover",
        (
            f'{result["inventory_cover_weeks"]:.2f} weeks'
            if result["inventory_cover_weeks"] is not None
            else "N/A"
        ),
    )

    # --------------------------------------------------------
    # Replenishment status
    # --------------------------------------------------------

    if result["inventory_position"] < result["reorder_point"]:
        st.warning(
            "**Replenishment required.** Inventory position "
            "is below the selected reorder point."
        )

    elif result["inventory_position"] == result["reorder_point"]:
        st.warning(
            "**Reorder threshold reached.** Inventory position "
            "is equal to the selected reorder point."
        )

    else:
        st.success(
            "**No immediate replenishment trigger.** Inventory "
            "position is above the selected reorder point."
        )

    # --------------------------------------------------------
    # Recommendation explanation
    # --------------------------------------------------------

    st.subheader("Recommendation Explanation")

    st.markdown(
        f"""
        - **Product:** {result["product_id"]}
        - **Store:** {result["store_id"]}
        - **Demand profile:** {result["demand_profile"]}
        - **Selected policy:** {result["policy"].title()}
        - **Average weekly demand:** {result["avg_weekly_demand"]:.2f} units
        - **Inventory position:** {result["inventory_position"]:.2f} units
        - **Reorder point:** {result["reorder_point"]:.2f} units
        - **Recommended reorder quantity:**
          {result["recommended_reorder_quantity"]:.2f} units
        """
    )

    st.caption(
        "Recommended reorder quantity is calculated as "
        "max(0, reorder point − inventory position). "
        "It is a simple top-up calculation, not an economic "
        "order quantity or supplier order recommendation."
    )

    # --------------------------------------------------------
    # Inventory position visualization
    # --------------------------------------------------------

    st.subheader("Inventory Position vs Reorder Point")

    position_data = pd.DataFrame({
        "Metric": [
            "Inventory Position",
            "Reorder Point",
        ],
        "Units": [
            result["inventory_position"],
            result["reorder_point"],
        ],
    })

    position_chart = (
        alt.Chart(position_data)
        .mark_bar()
        .encode(
            x=alt.X(
                "Units:Q",
                title="Units",
                scale=alt.Scale(zero=True),
            ),
            y=alt.Y(
                "Metric:N",
                title="",
            ),
            color=alt.Color(
                "Metric:N",
                scale=alt.Scale(
                    domain=["Inventory Position", "Reorder Point"],
                    range=["#245B83", "#C49A5A"],
                ),
                legend=None,
            ),
            tooltip=[
                "Metric",
                alt.Tooltip("Units:Q", format=".2f"),
            ],
        )
        .properties(
            height=190,
            title=alt.TitleParams(
                text="Available stock position vs replenishment threshold",
                anchor="start",
                color="#142B45",
                fontSize=14,
            ),
        )
        .configure_view(stroke="#E8EDF3")
        .configure_axis(
            labelColor="#526174",
            titleColor="#26384A",
            gridColor="#E9EEF4",
        )
    )

    st.altair_chart(
        position_chart,
        use_container_width=True,
    )

    # --------------------------------------------------------
    # POLICY COMPARISON TABLE
    # --------------------------------------------------------

    st.divider()
    st.header("Policy Comparison")

    st.write(
        "Compare the reorder-point thresholds and replenishment "
        "quantities calculated by all three policies."
    )

    policy_comparison = pd.DataFrame(
        result["policy_comparison"]
    )

    policy_labels = {
        "hybrid": "Hybrid Policy",
        "forecast": "Forecast-informed Policy",
        "historical": "Historical Demand Policy",
    }

    policy_comparison["Policy"] = (
        policy_comparison["policy"].map(policy_labels)
    )

    policy_comparison["Replenishment Status"] = (
        policy_comparison["reorder_required"].map({
            True: "Reorder triggered",
            False: "No reorder trigger",
        })
    )

    # Create a clean display table.
    display_comparison = policy_comparison[
        [
            "Policy",
            "reorder_point",
            "recommended_reorder_quantity",
            "Replenishment Status",
        ]
    ].copy()

    display_comparison.columns = [
        "Policy",
        "Reorder Point (units)",
        "Recommended Reorder (units)",
        "Status",
    ]

    display_comparison["Reorder Point (units)"] = (
        display_comparison["Reorder Point (units)"].map(
            lambda value: f"{value:.2f}"
        )
    )

    display_comparison["Recommended Reorder (units)"] = (
        display_comparison["Recommended Reorder (units)"].map(
            lambda value: f"{value:.2f}"
        )
    )

    # Static table instead of an interactive dataframe.
    st.table(display_comparison)

    st.caption(
        "All three policies use the same current inventory position. "
        "Only their reorder-point thresholds differ."
    )

    # --------------------------------------------------------
    # INVENTORY FORMULAS
    # --------------------------------------------------------

    with st.expander("Understand the inventory calculations"):

        st.markdown(
            """
            **1. Inventory position**

            Inventory position = On-hand + On-order − Committed stock

            **2. Reorder trigger**

            Replenishment is triggered when:

            Inventory position ≤ Reorder point

            **3. Recommended reorder quantity**

            Reorder quantity = max(0, Reorder point − Inventory position)

            **4. Inventory coverage**

            Inventory coverage = Inventory position ÷ Average weekly demand

            Coverage is an estimate based on average historical demand.
            It does not account for future demand variation or delivery timing.
            """
        )

elif saved_result is not None:
    st.info(
        "Your product, store, inventory inputs or policy have changed. "
        "Generate a new recommendation to refresh the results."
    )


# ============================================================
# 12. FOOTER
# ============================================================

st.divider()

st.caption(
    "RetailMind-360 | Inventory Planning Module"
)

st.caption(
    "Recommendations are based on historical demand statistics "
    "and backtested reorder policies. Validate actual inventory, "
    "supplier lead times, costs, order constraints and stock "
    "availability before operational use."
)
