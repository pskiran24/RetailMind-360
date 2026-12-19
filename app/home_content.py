
import streamlit as st

# ============================================================
# 1. PAGE HEADER
# ============================================================

st.title("Welcome to RetailMind-360")

st.markdown(
    "### Intelligent Demand Forecasting & Inventory Optimization"
)

st.markdown(
    """
    RetailMind-360 is an intelligent retail analytics and
    decision-support platform designed to help understand demand,
    optimize inventory, and make data-driven retail decisions.
    """
)

st.divider()


# ============================================================
# 2. PLATFORM OVERVIEW
# ============================================================

st.subheader("Platform Overview")

st.markdown(
    """
    Explore an integrated retail intelligence platform combining
    machine learning, demand forecasting, inventory optimization,
    business analytics, and natural-language querying.
    """
)

metric1, metric2, metric3, metric4 = st.columns(4)

with metric1:
    st.metric("Products", "3,049")

with metric2:
    st.metric("Stores", "10")

with metric3:
    st.metric("Product Categories", "3")

with metric4:
    st.metric("Historical Coverage", "274 weeks")


st.caption(
    "Dataset overview based on the M5 retail forecasting dataset "
    "integrated into RetailMind-360."
)

st.divider()


# ============================================================
# 3. PLATFORM CAPABILITIES
# ============================================================

st.subheader("Platform Capabilities")

st.markdown(
    "Explore the key capabilities available across the platform."
)

row1_col1, row1_col2 = st.columns(2)

with row1_col1:

    with st.container(border=True):

        st.markdown("### 📊 Executive Dashboard")

        st.markdown(
            """
            Monitor retail performance through business-level
            KPIs, sales trends, category comparisons, and
            store-level analytics.
            """
        )

        st.markdown(
            "**Key capabilities**"
        )

        st.markdown(
            """
            - Retail sales performance monitoring
            - Product and store analytics
            - Demand and inventory KPI overview
            """
        )

        if st.button(
            "Explore Executive Dashboard",
            key="home_dashboard",
            use_container_width=True
        ):
            st.switch_page("pages/1_Executive_Dashboard.py")


with row1_col2:

    with st.container(border=True):

        st.markdown("### 📦 Inventory Planner")

        st.markdown(
            """
            Generate product-store replenishment recommendations
            using demand behavior, forecast errors, and
            inventory policy calculations.
            """
        )

        st.markdown(
            "**Key capabilities**"
        )

        st.markdown(
            """
            - Hybrid reorder-point recommendations
            - Demand variability analysis
            - Inventory policy evaluation
            """
        )

        if st.button(
            "Open Inventory Planner",
            key="home_inventory",
            use_container_width=True
        ):
            st.switch_page("pages/2_Inventory_Planner.py")


row2_col1, row2_col2 = st.columns(2)

with row2_col1:

    with st.container(border=True):

        st.markdown("### 📈 Demand Forecast Explorer")

        st.markdown(
            """
            Explore historical demand predictions and generate
            future forecasts using RetailMind's horizon-based
            XGBoost forecasting strategy.
            """
        )

        st.markdown(
            "**Key capabilities**"
        )

        st.markdown(
            """
            - Product-store demand exploration
            - Recursive 4- and 8-week forecasts
            - Direct 13-week point forecasts
            """
        )

        if st.button(
            "Explore Demand Forecasts",
            key="home_forecast",
            use_container_width=True
        ):
            st.switch_page("pages/3_Demand_Forecast_Explorer.py")


with row2_col2:

    with st.container(border=True):

        st.markdown("### 🤖 AI Analytics")

        st.markdown(
            """
            Ask business questions in natural language.
            Generate validated SQL queries and explore
            the results directly from RetailMindDB.
            """
        )

        st.markdown(
            "**Key capabilities**"
        )

        st.markdown(
            """
            - Gemini-powered natural-language queries
            - SQL validation and read-only execution
            - Interactive charts and downloadable results
            """
        )

        if st.button(
            "Open AI Analytics",
            key="home_ai",
            use_container_width=True
        ):
            st.switch_page("pages/4_AI_Analytics.py")


st.divider()


# ============================================================
# 4. GETTING STARTED
# ============================================================

st.subheader("Getting Started")

st.markdown(
    """
    Follow this workflow to explore RetailMind-360:
    """
)

step1, step2, step3 = st.columns(3)

with step1:

    with st.container(border=True):

        st.markdown("### 01")

        st.markdown("**Explore performance**")

        st.caption(
            "Start with the Executive Dashboard to understand "
            "overall retail performance."
        )

with step2:

    with st.container(border=True):

        st.markdown("### 02")

        st.markdown("**Plan inventory**")

        st.caption(
            "Select a product and store in Inventory Planner "
            "to generate a replenishment recommendation."
        )

with step3:

    with st.container(border=True):

        st.markdown("### 03")

        st.markdown("**Discover insights**")

        st.caption(
            "Use Demand Forecast Explorer and AI Analytics "
            "to investigate demand patterns and business questions."
        )


st.divider()


# ============================================================
# 5. TECHNICAL OVERVIEW
# ============================================================

st.subheader("Technology Stack")

tech1, tech2, tech3, tech4 = st.columns(4)

with tech1:
    st.markdown("**Forecasting**")
    st.caption("Python · XGBoost")

with tech2:
    st.markdown("**Analytics**")
    st.caption("Pandas · Plotly")

with tech3:
    st.markdown("**Data Platform**")
    st.caption("SQL Server · Parquet")

with tech4:
    st.markdown("**Generative AI**")
    st.caption("Gemini · SQLGlot")


# ============================================================
# 6. FOOTER
# ============================================================

st.divider()

footer_left, footer_right = st.columns(2)

with footer_left:

    st.caption(
        "**RETAILMIND-360**"
    )

with footer_right:

    st.caption(
        "Intelligent Demand Forecasting & Inventory Optimization"
    )
