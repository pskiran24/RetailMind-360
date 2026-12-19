
import streamlit as st

# ============================================================
# 1. APPLICATION CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="RetailMind-360 | Retail Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# 2. GLOBAL DESIGN SYSTEM
# ============================================================

st.markdown(
    """
    <style>

    /* ========================================================
       GLOBAL LAYOUT
    ======================================================== */

    .stApp {
        background-color: #F5F7FB;
    }

    .block-container {
        max-width: 1500px;
        padding: 2rem 2.5rem 3rem 2.5rem;
    }

    /* ========================================================
       TYPOGRAPHY
    ======================================================== */

    h1, h2, h3 {
        color: #142B45;
        font-weight: 700;
        letter-spacing: -0.4px;
    }

    h1 {
        font-size: 2.15rem !important;
    }

    h2 {
        font-size: 1.55rem !important;
    }

    h3 {
        font-size: 1.15rem !important;
    }

    p {
        line-height: 1.65;
    }

    /* ========================================================
       CREAM SIDEBAR
    ======================================================== */

    section[data-testid="stSidebar"] {
        background-color: #F3EBDD;
        border-right: 1px solid #E5D9C6;
    }

    section[data-testid="stSidebar"] > div {
        background-color: #F3EBDD;
    }

    /* Sidebar headings and text */

    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] span {
        color: #26384A;
    }

    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
        color: #26384A;
    }

    section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
        color: #6F675B;
    }

    /* Navigation links */

    section[data-testid="stSidebar"] [data-testid="stPageLink"] {
        border-radius: 9px;
        margin-bottom: 5px;
    }

    section[data-testid="stSidebar"] [data-testid="stPageLink"] p {
        color: #26384A;
        font-weight: 500;
    }

    section[data-testid="stSidebar"] [data-testid="stPageLink"]:hover {
        background-color: #E7DCCB;
    }

    /* Navigation active state */

    section[data-testid="stSidebar"] [data-testid="stPageLink"][aria-current="page"] {
        background-color: #DED0BA;
        border-radius: 9px;
    }

    section[data-testid="stSidebar"] [data-testid="stPageLink"][aria-current="page"] p {
        color: #142B45;
        font-weight: 700;
    }

    /* Sidebar separators */

    section[data-testid="stSidebar"] hr {
        border-color: #D8CBB7;
    }

    /* Sidebar select boxes */

    section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
        background-color: #FFFCF6;
        border-color: #D9CDBB;
        border-radius: 9px;
    }

    section[data-testid="stSidebar"] div[data-baseweb="select"] * {
        color: #26384A;
    }

    /* Sidebar input fields */

    section[data-testid="stSidebar"] input,
    section[data-testid="stSidebar"] textarea {
        background-color: #FFFCF6;
        color: #26384A;
        border-color: #D9CDBB;
    }

    /* Sidebar multiselect tags */

    section[data-testid="stSidebar"] span[data-baseweb="tag"] {
        background-color: #D8C5A9;
        border: 1px solid #C7B18F;
    }

    section[data-testid="stSidebar"] span[data-baseweb="tag"] span {
        color: #26384A;
    }

    /* Sidebar checkboxes and radio buttons */

    section[data-testid="stSidebar"] [data-testid="stCheckbox"],
    section[data-testid="stSidebar"] [data-testid="stRadio"] {
        color: #26384A;
    }

    /* ========================================================
       METRIC CARDS
    ======================================================== */

    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E5EAF1;
        border-radius: 13px;
        padding: 18px 20px;
        box-shadow: 0 2px 8px rgba(20, 43, 69, 0.04);
    }

    div[data-testid="stMetricLabel"] {
        color: #64748B;
        font-size: 0.85rem;
        font-weight: 600;
    }

    div[data-testid="stMetricValue"] {
        color: #142B45;
        font-weight: 750;
    }

    /* ========================================================
       CONTAINERS
    ======================================================== */

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF;
        border: 1px solid #E5EAF1;
        border-radius: 13px;
    }

    /* ========================================================
       EXPANDERS
    ======================================================== */

    details[data-testid="stExpander"] {
        background-color: #FFFFFF;
        border: 1px solid #E5EAF1;
        border-radius: 11px;
    }

    /* ========================================================
       INPUT CONTROLS
    ======================================================== */

    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div,
    div[data-baseweb="textarea"] {
        border-radius: 9px;
    }

    div[data-testid="stTextArea"] textarea {
        border-radius: 9px;
    }

    /* ========================================================
       BUTTONS
    ======================================================== */

    div.stButton > button,
    div.stDownloadButton > button {
        border-radius: 9px;
        font-weight: 600;
        min-height: 40px;
        transition: all 0.2s ease;
    }

    div.stButton > button[kind="primary"] {
        background-color: #1D5D91;
        border-color: #1D5D91;
        color: #FFFFFF;
    }

    div.stButton > button[kind="primary"]:hover {
        background-color: #174A75;
        border-color: #174A75;
    }

    /* ========================================================
       DATA TABLES
    ======================================================== */

    div[data-testid="stDataFrame"] {
        border: 1px solid #E5EAF1;
        border-radius: 11px;
        overflow: hidden;
    }

    /* ========================================================
       CHARTS
    ======================================================== */

    div[data-testid="stPlotlyChart"],
    div[data-testid="stVegaLiteChart"] {
        background-color: #FFFFFF;
        border: 1px solid #E9EDF3;
        border-radius: 13px;
        padding: 8px;
    }

    /* ========================================================
       DIVIDERS
    ======================================================== */

    hr {
        border-color: #E4EAF1;
    }

    /* ========================================================
       RESPONSIVE LAYOUT
    ======================================================== */

    @media (max-width: 768px) {

        .block-container {
            padding: 1rem;
        }

        h1 {
            font-size: 1.7rem !important;
        }

    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# 3. PAGE DEFINITIONS
# ============================================================

home_page = st.Page(
    "home_content.py",
    title="Home",
    icon="🏠",
    default=True
)

dashboard_page = st.Page(
    "pages/1_Executive_Dashboard.py",
    title="Executive Dashboard",
    icon="📊"
)

inventory_page = st.Page(
    "pages/2_Inventory_Planner.py",
    title="Inventory Planner",
    icon="📦"
)

forecast_page = st.Page(
    "pages/3_Demand_Forecast_Explorer.py",
    title="Demand Forecast Explorer",
    icon="📈"
)

ai_analytics_page = st.Page(
    "pages/4_AI_Analytics.py",
    title="AI Analytics",
    icon="🤖"
)


# ============================================================
# 4. APPLICATION NAVIGATION
# ============================================================

navigation = st.navigation(
    [
        home_page,
        dashboard_page,
        inventory_page,
        forecast_page,
        ai_analytics_page
    ],
    position="sidebar"
)


# ============================================================
# 5. RUN APPLICATION
# ============================================================

navigation.run()
