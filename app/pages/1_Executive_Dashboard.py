
import streamlit as st
import pandas as pd
import numpy as np
import json
import altair as alt
import sys

from pathlib import Path

# ============================================================
# PROJECT ROOT / IMPORT PATH
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ============================================================
# EXECUTIVE DASHBOARD VISUAL SYSTEM
# ============================================================

st.markdown(
    """
    <style>
    .block-container {
        max-width: 1500px;
        padding-top: 1.8rem;
        padding-bottom: 3rem;
    }

    .dashboard-intro {
        color: #64748B;
        font-size: 0.98rem;
        margin-top: -0.55rem;
        margin-bottom: 1.4rem;
    }

    .section-note {
        color: #64748B;
        font-size: 0.84rem;
    }

    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E5EAF1;
        border-radius: 14px;
        padding: 17px 19px;
        box-shadow: 0 3px 10px rgba(20, 43, 69, 0.045);
        min-height: 112px;
    }

    div[data-testid="stMetricLabel"] {
        color: #64748B;
        font-size: 0.84rem;
        font-weight: 600;
    }

    div[data-testid="stMetricValue"] {
        color: #142B45;
        font-weight: 750;
    }

    div[data-testid="stPlotlyChart"],
    div[data-testid="stVegaLiteChart"] {
        background: #FFFFFF;
        border: 1px solid #E5EAF1;
        border-radius: 14px;
        padding: 9px;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid #E5EAF1;
        border-radius: 11px;
        overflow: hidden;
    }

    details[data-testid="stExpander"] {
        background: #FFFFFF;
        border: 1px solid #E5EAF1;
        border-radius: 12px;
    }

    hr {
        border-color: #E4EAF1;
        margin-top: 1.6rem;
        margin-bottom: 1.6rem;
    }

    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: #26384A;
    }

    section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
        color: #6F675B;
    }

    @media (max-width: 768px) {
        .block-container {
            padding: 1rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True
)


def _retailmind_altair_theme():
    """Consistent chart styling for the Executive Dashboard."""
    return {
        "config": {
            "background": "#FFFFFF",
            "view": {
                "stroke": "#E8EDF3"
            },
            "axis": {
                "labelColor": "#526174",
                "titleColor": "#26384A",
                "gridColor": "#E9EEF4",
                "domainColor": "#D7E0EA",
                "tickColor": "#D7E0EA",
                "labelFont": "Arial",
                "titleFont": "Arial",
                "titleFontWeight": 600
            },
            "legend": {
                "labelColor": "#526174",
                "titleColor": "#26384A"
            },
            "title": {
                "color": "#142B45",
                "font": "Arial",
                "fontSize": 15,
                "fontWeight": 700
            },
            "range": {
                "category": [
                    "#245B83",
                    "#4D83A8",
                    "#8BAFC5",
                    "#C49A5A",
                    "#78917D",
                    "#9B829F"
                ]
            }
        }
    }


try:
    alt.themes.register("retailmind", _retailmind_altair_theme)
    alt.themes.enable("retailmind")
except Exception:
    # Avoid preventing the dashboard from loading if the theme
    # has already been registered during a Streamlit rerun.
    pass

from src.data.sql_loader import (
    test_sql_connection,
    load_sales_kpis,
    load_revenue_by_category,
    load_revenue_by_store,
    load_weekly_revenue,
    load_category_store_performance
)


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Executive Dashboard | RetailMind-360",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Executive Dashboard")

st.markdown(
    '<div class="dashboard-intro">'
    'A consolidated view of retail sales, demand patterns, '
    'forecast quality and inventory policy performance.'
    '</div>',
    unsafe_allow_html=True
)


# ============================================================
# 2. PROJECT PATHS
# ============================================================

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

PROFILE_ORDER = [
    "Frequent",
    "Occasional zero",
    "Intermittent",
    "Highly intermittent"
]


# ============================================================
# 3. HELPER FUNCTIONS
# ============================================================

def find_metric(data, target):
    """Find a metric recursively in nested dictionaries."""

    if not isinstance(data, dict):
        return None

    target = target.lower()

    for key, value in data.items():

        normalized_key = (
            str(key)
            .strip()
            .lower()
            .replace("-", "_")
            .replace(" ", "_")
        )

        if normalized_key == target:
            return value

    for value in data.values():

        if isinstance(value, dict):

            result = find_metric(value, target)

            if result is not None:
                return result

    return None


def money(value):
    """Format revenue in USD."""

    if value is None or pd.isna(value):
        return "N/A"

    return f"${value:,.2f}"


def compact_money(value):
    """Format revenue using millions or thousands."""

    if value is None or pd.isna(value):
        return "N/A"

    if abs(value) >= 1_000_000:
        return f"${value / 1_000_000:.2f}M"

    if abs(value) >= 1_000:
        return f"${value / 1_000:.2f}K"

    return f"${value:,.2f}"


# ============================================================
# 4. LOAD INVENTORY AND FORECASTING DATA
# ============================================================

@st.cache_data
def load_dashboard_data():

    inventory = pd.read_parquet(
        INVENTORY_DIR / "hybrid_inventory_policy.parquet"
    )

    demand_stats = pd.read_parquet(
        INVENTORY_DIR / "product_store_demand_statistics.parquet"
    )

    with open(
        INVENTORY_DIR / "hybrid_policy_summary.json",
        "r"
    ) as f:
        inventory_summary = json.load(f)

    profile_performance = pd.read_csv(
        INVENTORY_DIR / "hybrid_policy_by_demand_profile.csv"
    )

    profile_performance.columns = (
        profile_performance.columns
        .str.strip()
        .str.lower()
    )

    metadata_path = MODEL_DIR / "model_metadata.json"

    if metadata_path.exists():

        with open(metadata_path, "r") as f:
            model_metadata = json.load(f)

    else:
        model_metadata = {}

    required_inventory = {
        "product_id",
        "store_id",
        "hybrid_rop",
        "forecast_rop",
        "empirical_rop"
    }

    required_stats = {
        "product_id",
        "store_id",
        "avg_weekly_demand",
        "std_weekly_demand",
        "zero_sales_pct"
    }

    missing_inventory = (
        required_inventory - set(inventory.columns)
    )

    missing_stats = (
        required_stats - set(demand_stats.columns)
    )

    if missing_inventory:
        raise ValueError(
            f"Missing inventory columns: {missing_inventory}"
        )

    if missing_stats:
        raise ValueError(
            f"Missing demand statistics columns: {missing_stats}"
        )

    if inventory.duplicated(
        ["product_id", "store_id"]
    ).any():

        raise ValueError(
            "Duplicate product-store combinations in inventory."
        )

    if demand_stats.duplicated(
        ["product_id", "store_id"]
    ).any():

        raise ValueError(
            "Duplicate product-store combinations in demand statistics."
        )

    dashboard_data = inventory.merge(
        demand_stats,
        on=["product_id", "store_id"],
        how="left",
        validate="one_to_one",
        suffixes=("", "_stats")
    )

    if dashboard_data["avg_weekly_demand"].isna().any():
        raise ValueError(
            "Missing demand statistics for some product-store records."
        )

    dashboard_data["demand_profile"] = pd.cut(
        dashboard_data["zero_sales_pct"],
        bins=[-np.inf, 10, 30, 50, np.inf],
        labels=PROFILE_ORDER,
        right=True
    ).astype("string")

    return (
        dashboard_data,
        inventory_summary,
        profile_performance,
        model_metadata
    )


# ============================================================
# 5. LOAD SQL SERVER DATA
# ============================================================

@st.cache_data(ttl=3600)
def load_sql_dashboard_data():

    connection = test_sql_connection()

    if not connection["connected"]:
        raise ConnectionError("SQL Server connection failed.")

    kpis = load_sales_kpis()

    category_data = load_revenue_by_category()

    store_data = load_revenue_by_store()

    weekly_data = load_weekly_revenue()

    category_store_data = load_category_store_performance()

    return (
        connection,
        kpis,
        category_data,
        store_data,
        weekly_data,
        category_store_data
    )


# ============================================================
# 6. LOAD APPLICATION DATA
# ============================================================

try:

    (
        dashboard_data,
        inventory_summary,
        profile_performance,
        model_metadata
    ) = load_dashboard_data()

except Exception as e:

    st.error(f"Inventory dashboard data loading failed: {e}")
    st.stop()


try:

    (
        sql_connection,
        sales_kpis,
        category_data,
        store_data,
        weekly_data,
        category_store_data
    ) = load_sql_dashboard_data()

    sql_available = True

except Exception as e:

    sql_available = False
    st.error(f"SQL Server data loading failed: {e}")


# ============================================================
# 7. SIDEBAR FILTERS
# ============================================================

st.sidebar.header("Dashboard Filters")

st.sidebar.caption(
    "Refine product-store inventory analytics using the filters below."
)

categories = (
    sorted(
        dashboard_data["category"]
        .dropna()
        .unique()
        .tolist()
    )
    if "category" in dashboard_data.columns
    else []
)

stores = sorted(
    dashboard_data["store_id"]
    .dropna()
    .unique()
    .tolist()
)

selected_categories = st.sidebar.multiselect(
    "Select Category",
    options=categories,
    default=categories
)

selected_stores = st.sidebar.multiselect(
    "Select Store",
    options=stores,
    default=stores
)

filtered_data = dashboard_data.copy()

if categories:
    filtered_data = filtered_data[
        filtered_data["category"].isin(selected_categories)
    ]

filtered_data = filtered_data[
    filtered_data["store_id"].isin(selected_stores)
]

if filtered_data.empty:

    st.warning("No records match the selected filters.")
    st.stop()

st.sidebar.divider()

st.sidebar.caption(
    "Inventory filters apply to product-store analytics. "
    "SQL sales KPIs show the complete database totals."
)

if st.sidebar.button("Refresh Dashboard"):

    st.cache_data.clear()
    st.rerun()


# ============================================================
# 8. BUSINESS OVERVIEW
# ============================================================

st.header("Business Overview")
st.caption("Inventory planning footprint for the selected product-store scope.")

total_combinations = len(filtered_data)

total_products = filtered_data["product_id"].nunique()

total_stores = filtered_data["store_id"].nunique()

average_demand = filtered_data["avg_weekly_demand"].mean()

average_hybrid_rop = filtered_data["hybrid_rop"].mean()

aggregate_rop = filtered_data["hybrid_rop"].sum()

col1, col2, col3 = st.columns(3)

col1.metric(
    "Product-Store Combinations",
    f"{total_combinations:,}"
)

col2.metric(
    "Unique Products",
    f"{total_products:,}"
)

col3.metric(
    "Stores",
    f"{total_stores:,}"
)

col4, col5, col6 = st.columns(3)

col4.metric(
    "Average Weekly Demand",
    f"{average_demand:.2f} units"
)

col5.metric(
    "Average Hybrid ROP",
    f"{average_hybrid_rop:.2f} units"
)

col6.metric(
    "Aggregate Reorder-Point Thresholds",
    f"{aggregate_rop:,.0f} units"
)

st.caption(
    "Aggregate reorder-point thresholds are the sum of "
    "product-store reorder points. They do not represent "
    "actual inventory held or required."
)

st.divider()


# ============================================================
# 9. SQL SERVER SALES OVERVIEW
# ============================================================

st.header("Retail Sales Performance")
st.caption("Sales KPIs are sourced from the SQL Server fact table and are not affected by the inventory filters.")

if sql_available:

    st.success(
        f"Connected to {sql_connection['database']} "
        f"on {sql_connection['server']}"
    )

    sql_col1, sql_col2, sql_col3 = st.columns(3)

    sql_col1.metric(
        "Total Revenue",
        compact_money(sales_kpis["total_revenue"])
    )

    sql_col2.metric(
        "Units Sold",
        f"{int(sales_kpis['total_units_sold']):,}"
    )

    sql_col3.metric(
        "Fact Records",
        f"{int(sales_kpis['total_fact_rows']):,}"
    )

    sql_col4, sql_col5, sql_col6 = st.columns(3)

    sql_col4.metric(
        "Products",
        f"{int(sales_kpis['unique_products']):,}"
    )

    sql_col5.metric(
        "Stores",
        f"{int(sales_kpis['unique_stores']):,}"
    )

    sql_col6.metric(
        "Weeks",
        f"{int(sales_kpis['unique_weeks']):,}"
    )

    st.caption(
        "Revenue is calculated from recorded sales prices. "
        "It is revenue, not profit or gross margin."
    )

else:

    st.warning(
        "SQL sales analytics are unavailable. "
        "The forecasting and inventory sections remain available."
    )

st.divider()


# ============================================================
# 10. REVENUE BY CATEGORY
# ============================================================

if sql_available:

    st.header("Revenue by Category")

    category_col1, category_col2 = st.columns(2)

    with category_col1:

        category_revenue_plot = (
            alt.Chart(category_data)
            .mark_bar()
            .encode(
                x=alt.X(
                    "total_revenue:Q",
                    title="Revenue (USD)",
                    axis=alt.Axis(format="~s")
                ),
                y=alt.Y(
                    "category:N",
                    title="Category",
                    sort="-x"
                ),
                tooltip=[
                    "category",
                    alt.Tooltip(
                        "total_revenue:Q",
                        title="Revenue",
                        format=",.2f"
                    ),
                    alt.Tooltip(
                        "total_units_sold:Q",
                        title="Units sold",
                        format=",.0f"
                    ),
                    "unique_products"
                ]
            )
            .properties(height=280)
        )

        st.altair_chart(
            category_revenue_plot,
            use_container_width=True
        )

    with category_col2:

        category_units_plot = (
            alt.Chart(category_data)
            .mark_bar()
            .encode(
                x=alt.X(
                    "total_units_sold:Q",
                    title="Units sold",
                    axis=alt.Axis(format="~s")
                ),
                y=alt.Y(
                    "category:N",
                    title="Category",
                    sort="-x"
                ),
                tooltip=[
                    "category",
                    "total_units_sold",
                    alt.Tooltip(
                        "total_revenue:Q",
                        format=",.2f"
                    )
                ]
            )
            .properties(height=280)
        )

        st.altair_chart(
            category_units_plot,
            use_container_width=True
        )

    st.dataframe(
        category_data,
        use_container_width=True,
        hide_index=True
    )

    st.divider()


# ============================================================
# 11. REVENUE BY STORE
# ============================================================

if sql_available:

    st.header("Store Performance")

    store_revenue_plot = (
        alt.Chart(store_data)
        .mark_bar()
        .encode(
            x=alt.X(
                "total_revenue:Q",
                title="Revenue (USD)",
                axis=alt.Axis(format="~s")
            ),
            y=alt.Y(
                "store_id:N",
                title="Store",
                sort="-x"
            ),
            color=alt.Color(
                "state_id:N",
                title="State"
            ),
            tooltip=[
                "store_id",
                "state_id",
                alt.Tooltip(
                    "total_revenue:Q",
                    format=",.2f"
                ),
                alt.Tooltip(
                    "total_units_sold:Q",
                    format=",.0f"
                )
            ]
        )
        .properties(height=350)
    )

    st.altair_chart(
        store_revenue_plot,
        use_container_width=True
    )

    st.dataframe(
        store_data,
        use_container_width=True,
        hide_index=True
    )

    st.divider()


# ============================================================
# 12. WEEKLY REVENUE TREND
# ============================================================

if sql_available:

    st.header("Weekly Revenue Trend")

    weekly_data = weekly_data.sort_values(
        "week_start_date"
    )

    weekly_revenue_plot = (
        alt.Chart(weekly_data)
        .mark_line()
        .encode(
            x=alt.X(
                "week_start_date:T",
                title="Week"
            ),
            y=alt.Y(
                "total_revenue:Q",
                title="Weekly revenue (USD)",
                axis=alt.Axis(format="~s")
            ),
            tooltip=[
                alt.Tooltip(
                    "week_start_date:T",
                    title="Week starting"
                ),
                alt.Tooltip(
                    "total_revenue:Q",
                    title="Revenue",
                    format=",.2f"
                ),
                alt.Tooltip(
                    "total_units_sold:Q",
                    title="Units sold",
                    format=",.0f"
                ),
                "observed_days"
            ]
        )
        .properties(height=350)
    )

    st.altair_chart(
        weekly_revenue_plot,
        use_container_width=True
    )

    st.caption(
        "The final week may contain fewer than seven observed days. "
        "The chart uses the actual recorded weekly totals."
    )

    st.divider()


# ============================================================
# 13. CATEGORY-STORE PERFORMANCE
# ============================================================

if sql_available:

    st.header("Category and Store Performance")

    category_store_data["category_store"] = (
        category_store_data["category"]
        + " | "
        + category_store_data["store_id"]
    )

    category_store_plot = (
        alt.Chart(category_store_data)
        .mark_bar()
        .encode(
            x=alt.X(
                "total_revenue:Q",
                title="Revenue (USD)",
                axis=alt.Axis(format="~s")
            ),
            y=alt.Y(
                "category_store:N",
                title="Category | Store",
                sort="-x"
            ),
            color=alt.Color(
                "category:N",
                title="Category"
            ),
            tooltip=[
                "category",
                "store_id",
                "state_id",
                alt.Tooltip(
                    "total_revenue:Q",
                    format=",.2f"
                ),
                "total_units_sold"
            ]
        )
        .properties(height=400)
    )

    st.altair_chart(
        category_store_plot,
        use_container_width=True
    )

    st.dataframe(
        category_store_data.drop(
            columns=["category_store"]
        ),
        use_container_width=True,
        hide_index=True
    )

    st.divider()


# ============================================================
# 14. INVENTORY POLICY PERFORMANCE
# ============================================================

st.header("Inventory Policy Performance")
st.caption("Backtested performance indicators for the selected inventory scope.")

policy_col1, policy_col2, policy_col3 = st.columns(3)

policy_col1.metric(
    "Hybrid Coverage",
    f'{inventory_summary["coverage_percent"]:.2f}%'
)

policy_col2.metric(
    "Average Reorder Point",
    f'{inventory_summary["average_reorder_point"]:.2f} units'
)

policy_col3.metric(
    "Total Excess-Demand Gap",
    f'{inventory_summary["total_excess_demand_gap"]:,.0f} units'
)

st.info(
    "Coverage is a two-week demand-threshold proxy from the "
    "historical backtest. It is not an actual operational fill rate "
    "or proof of a 95% service level."
)

st.divider()


# ============================================================
# 15. REORDER POLICY COMPARISON
# ============================================================

st.header("Reorder Policy Comparison")

policy_comparison = pd.DataFrame({

    "Policy": [
        "Historical",
        "Forecast-informed",
        "Empirical profile-based",
        "Hybrid"
    ],

    "Coverage": [
        82.93,
        85.55,
        88.74,
        91.90
    ],

    "Average ROP": [
        30.72,
        28.82,
        31.51,
        35.68
    ],

    "Total Gap": [
        890682,
        770942,
        1240425,
        616670
    ]

})

st.dataframe(
    policy_comparison.rename(
        columns={
            "Coverage": "Coverage (%)",
            "Average ROP": "Average ROP (units)",
            "Total Gap": "Total Excess-Demand Gap (units)"
        }
    ),
    use_container_width=True,
    hide_index=True
)

chart_col1, chart_col2 = st.columns(2)

policy_order = [
    "Hybrid",
    "Empirical profile-based",
    "Forecast-informed",
    "Historical"
]

with chart_col1:

    coverage_plot = (
        alt.Chart(policy_comparison)
        .mark_bar()
        .encode(
            x=alt.X(
                "Coverage:Q",
                title="Coverage (%)",
                scale=alt.Scale(domain=[0, 100])
            ),
            y=alt.Y(
                "Policy:N",
                title="Policy",
                sort=policy_order
            ),
            tooltip=[
                "Policy",
                alt.Tooltip(
                    "Coverage:Q",
                    format=".2f"
                )
            ]
        )
        .properties(height=250)
    )

    st.altair_chart(
        coverage_plot,
        use_container_width=True
    )

with chart_col2:

    rop_plot = (
        alt.Chart(policy_comparison)
        .mark_bar()
        .encode(
            x=alt.X(
                "Average ROP:Q",
                title="Reorder point (units)"
            ),
            y=alt.Y(
                "Policy:N",
                title="Policy",
                sort=policy_order
            ),
            tooltip=[
                "Policy",
                "Average ROP"
            ]
        )
        .properties(height=250)
    )

    st.altair_chart(
        rop_plot,
        use_container_width=True
    )

st.divider()


# ============================================================
# 16. DEMAND PROFILE ANALYSIS
# ============================================================

st.header("Demand Profile Analysis")

profile_counts = (
    filtered_data["demand_profile"]
    .value_counts()
    .reindex(
        PROFILE_ORDER,
        fill_value=0
    )
    .rename_axis("Demand Profile")
    .reset_index(name="Product-Store Count")
)

profile_col1, profile_col2 = st.columns(2)

with profile_col1:

    profile_distribution_plot = (
        alt.Chart(profile_counts)
        .mark_bar()
        .encode(
            x=alt.X(
                "Product-Store Count:Q",
                title="Product-store combinations"
            ),
            y=alt.Y(
                "Demand Profile:N",
                title="Demand profile",
                sort=PROFILE_ORDER
            ),
            tooltip=[
                "Demand Profile",
                "Product-Store Count"
            ]
        )
        .properties(height=250)
    )

    st.altair_chart(
        profile_distribution_plot,
        use_container_width=True
    )

with profile_col2:

    profile_summary = (
        filtered_data
        .groupby(
            "demand_profile",
            observed=False
        )
        .agg(
            product_store_count=(
                "product_id",
                "size"
            ),
            average_weekly_demand=(
                "avg_weekly_demand",
                "mean"
            ),
            average_zero_sales_pct=(
                "zero_sales_pct",
                "mean"
            )
        )
        .reindex(PROFILE_ORDER)
        .reset_index()
    )

    profile_summary.columns = [
        "Demand Profile",
        "Product-Store Count",
        "Average Weekly Demand",
        "Average Zero-Sales (%)"
    ]

    st.dataframe(
        profile_summary.round(2),
        use_container_width=True,
        hide_index=True
    )

st.divider()


# ============================================================
# 17. HYBRID COVERAGE BY DEMAND PROFILE
# ============================================================

st.header("Hybrid Coverage by Demand Profile")

required_profile_columns = {
    "demand_profile",
    "forecast_coverage",
    "hybrid_coverage"
}

if required_profile_columns.issubset(
    profile_performance.columns
):

    coverage_data = profile_performance[
        [
            "demand_profile",
            "forecast_coverage",
            "hybrid_coverage"
        ]
    ].copy()

    coverage_data["forecast_coverage"] = pd.to_numeric(
        coverage_data["forecast_coverage"],
        errors="coerce"
    )

    coverage_data["hybrid_coverage"] = pd.to_numeric(
        coverage_data["hybrid_coverage"],
        errors="coerce"
    )

    coverage_data = coverage_data.dropna()

    coverage_long = coverage_data.melt(
        id_vars=["demand_profile"],
        value_vars=[
            "forecast_coverage",
            "hybrid_coverage"
        ],
        var_name="Policy",
        value_name="Coverage"
    )

    coverage_long["Policy"] = (
        coverage_long["Policy"].map({
            "forecast_coverage": "Forecast-informed",
            "hybrid_coverage": "Hybrid"
        })
    )

    if (
        not coverage_long.empty
        and coverage_long["Coverage"].between(0, 100).all()
    ):

        coverage_plot = (
            alt.Chart(coverage_long)
            .mark_bar()
            .encode(
                x=alt.X(
                    "Coverage:Q",
                    title="Coverage (%)",
                    scale=alt.Scale(domain=[0, 100])
                ),
                y=alt.Y(
                    "demand_profile:N",
                    title="Demand profile",
                    sort=PROFILE_ORDER
                ),
                color=alt.Color(
                    "Policy:N",
                    title="Inventory policy"
                ),
                yOffset="Policy:N",
                tooltip=[
                    "demand_profile",
                    "Policy",
                    alt.Tooltip(
                        "Coverage:Q",
                        format=".2f"
                    )
                ]
            )
            .properties(height=300)
        )

        st.altair_chart(
            coverage_plot,
            use_container_width=True
        )

        st.dataframe(
            coverage_data.round(2),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.error("Invalid coverage values detected.")

else:

    st.warning(
        "Required demand-profile coverage columns are missing."
    )

st.divider()


# ============================================================
# 18. INVENTORY RECOMMENDATION OVERVIEW
# ============================================================

st.header("Inventory Recommendation Overview")

recommendation_data = filtered_data.copy()

recommendation_data["rop_difference"] = (
    recommendation_data["hybrid_rop"]
    - recommendation_data["forecast_rop"]
)

recommendation_data["policy_action"] = np.where(
    recommendation_data["rop_difference"] > 0,
    "Additional protection",
    "Same as forecast policy"
)

action_counts = (
    recommendation_data["policy_action"]
    .value_counts()
    .rename_axis("Policy Action")
    .reset_index(name="Product-Store Count")
)

col1, col2 = st.columns(2)

with col1:

    action_plot = (
        alt.Chart(action_counts)
        .mark_bar()
        .encode(
            x=alt.X(
                "Product-Store Count:Q",
                title="Product-store combinations"
            ),
            y=alt.Y(
                "Policy Action:N",
                title="Policy impact",
                sort="-x"
            ),
            tooltip=[
                "Policy Action",
                "Product-Store Count"
            ]
        )
        .properties(height=250)
    )

    st.altair_chart(
        action_plot,
        use_container_width=True
    )

with col2:

    rop_data = (
        recommendation_data[["hybrid_rop"]]
        .dropna()
        .copy()
    )

    p99 = rop_data["hybrid_rop"].quantile(0.99)

    normal_rop = rop_data[
        rop_data["hybrid_rop"] <= p99
    ].copy()

    normal_rop["ROP Range"] = pd.cut(
        normal_rop["hybrid_rop"],
        bins=10,
        include_lowest=True,
        precision=1
    )

    rop_distribution = (
        normal_rop.groupby(
            "ROP Range",
            observed=False
        )
        .size()
        .reset_index(name="Product-Store Count")
    )

    rop_distribution["ROP Range"] = (
        rop_distribution["ROP Range"]
        .map(lambda interval: (
            f"{interval.left:.1f} – {interval.right:.1f}"
        ))
    )

    rop_plot = (
        alt.Chart(rop_distribution)
        .mark_bar()
        .encode(
            x=alt.X(
                "Product-Store Count:Q",
                title="Product-store combinations"
            ),
            y=alt.Y(
                "ROP Range:N",
                title="Hybrid reorder point range (units)",
                sort=None
            ),
            tooltip=[
                "ROP Range",
                "Product-Store Count"
            ]
        )
        .properties(height=300)
    )

    st.altair_chart(
        rop_plot,
        use_container_width=True
    )

    outlier_count = len(rop_data) - len(normal_rop)

    st.caption(
        f"Showing reorder points up to the 99th percentile "
        f"({p99:.2f} units). {outlier_count:,} combinations "
        "are excluded from this chart only."
    )

st.divider()


# ============================================================
# 19. PRODUCT-STORE INVENTORY OVERVIEW
# ============================================================

st.header("Product-Store Inventory Overview")

display_columns = [
    "product_id",
    "store_id",
    "demand_profile",
    "avg_weekly_demand",
    "std_weekly_demand",
    "forecast_rop",
    "empirical_rop",
    "hybrid_rop"
]

display_columns = [
    column
    for column in display_columns
    if column in recommendation_data.columns
]

top_products = (
    recommendation_data[display_columns]
    .sort_values(
        "hybrid_rop",
        ascending=False
    )
    .head(100)
    .round(2)
)

st.dataframe(
    top_products,
    use_container_width=True,
    hide_index=True
)

st.caption(
    "Showing the 100 product-store combinations with the "
    "highest hybrid reorder points."
)

st.divider()


# ============================================================
# 20. FORECAST MODEL PERFORMANCE
# ============================================================

st.header("Forecast Model Performance")

if model_metadata:

    test_mae = find_metric(
        model_metadata,
        "test_mae"
    )

    test_rmse = find_metric(
        model_metadata,
        "test_rmse"
    )

    test_wape = find_metric(
        model_metadata,
        "test_wape_pct"
    )

    best_iteration = find_metric(
        model_metadata,
        "best_iteration"
    )

    model_col1, model_col2, model_col3 = st.columns(3)

    model_col1.metric(
        "Test MAE",
        f"{float(test_mae):.3f}"
        if test_mae is not None
        else "N/A"
    )

    model_col2.metric(
        "Test RMSE",
        f"{float(test_rmse):.3f}"
        if test_rmse is not None
        else "N/A"
    )

    model_col3.metric(
        "Test WAPE",
        f"{float(test_wape):.2f}%"
        if test_wape is not None
        else "N/A"
    )

    if best_iteration is not None:

        st.write(
            f"**Best XGBoost iteration:** {best_iteration}"
        )

    st.caption(
        "Metrics are from the saved chronological test evaluation."
    )

else:

    st.warning("Model metadata not found.")

st.divider()


# ============================================================
# 21. FOOTER
# ============================================================

st.caption(
    "RetailMind-360 | Intelligent Demand Forecasting "
    "& Inventory Optimization"
)

st.caption(
    "Revenue represents recorded sales, not profit. "
    "Inventory recommendations are based on historical training "
    "statistics and backtested reorder policies. Actual inventory, "
    "costs, supplier constraints and lead times must be validated "
    "before operational deployment."
)
