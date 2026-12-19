import sys
from pathlib import Path
import json

import joblib
import numpy as np
import pandas as pd
import streamlit as st
import xgboost as xgb


# ============================================================
# PAGE CONFIGURATION AND SHARED VISUAL THEME
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

st.markdown(
    """
    <style>
    /* RetailMind-360 shared light theme */
    .stApp {
        background: #F5F7FB;
        color: #26384A;
    }

    [data-testid="stHeader"] {
        background: rgba(245, 247, 251, 0.92);
    }

    [data-testid="stSidebar"] {
        background: #F3EBDD;
        border-right: 1px solid #E4D9C8;
    }

    [data-testid="stSidebar"] * {
        color: #26384A;
    }

    [data-testid="stSidebar"] [aria-current="page"] {
        background: #DED0BA;
        border-radius: 8px;
    }

    .block-container {
        padding-top: 2.1rem;
        padding-bottom: 3rem;
        max-width: 1440px;
    }

    h1, h2, h3 {
        color: #142B45;
        letter-spacing: -0.025em;
    }

    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E4EAF1;
        border-radius: 12px;
        padding: 16px 18px;
        box-shadow: 0 2px 8px rgba(20, 43, 69, 0.035);
    }

    [data-testid="stMetricLabel"] {
        color: #64748B;
        font-weight: 600;
    }

    [data-testid="stMetricValue"] {
        color: #142B45;
        font-weight: 700;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid #E1E8F0;
        border-radius: 10px;
        overflow: hidden;
    }

    div.stButton > button,
    div.stDownloadButton > button {
        border-radius: 8px;
        font-weight: 600;
        min-height: 2.65rem;
    }

    div.stButton > button[kind="primary"] {
        background: #1D5D91;
        border: 1px solid #1D5D91;
        color: #FFFFFF;
    }

    div.stButton > button[kind="primary"]:hover {
        background: #174A75;
        border-color: #174A75;
        color: #FFFFFF;
    }

    div[data-testid="stAlert"] {
        border-radius: 10px;
    }

    div[data-testid="stExpander"] {
        background: #FFFFFF;
        border: 1px solid #E4EAF1;
        border-radius: 10px;
    }

    hr {
        border-color: #E1E8F0;
    }

    .rm-hero {
        background: linear-gradient(115deg, #FFFFFF 0%, #EDF3F8 100%);
        border: 1px solid #E1E8F0;
        border-radius: 16px;
        padding: 25px 28px;
        margin: 0 0 24px 0;
        box-shadow: 0 3px 12px rgba(20, 43, 69, 0.035);
    }

    .rm-eyebrow {
        color: #1D5D91;
        font-size: 0.76rem;
        font-weight: 800;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        margin-bottom: 8px;
    }

    .rm-hero-title {
        color: #142B45;
        font-size: 2rem;
        font-weight: 750;
        line-height: 1.2;
        margin: 0 0 8px 0;
    }

    .rm-hero-copy {
        color: #526579;
        font-size: 1rem;
        line-height: 1.6;
        margin: 0;
        max-width: 900px;
    }

    .rm-section-note {
        color: #64748B;
        font-size: 0.91rem;
        margin-top: -0.45rem;
        margin-bottom: 1rem;
    }

    @media (max-width: 768px) {
        .block-container {
            padding-top: 1.2rem;
        }
        .rm-hero {
            padding: 20px;
        }
        .rm-hero-title {
            font-size: 1.6rem;
        }
    }
    </style>

    <div class="rm-hero">
        <div class="rm-eyebrow">RetailMind-360 · Forecasting &amp; Analytics</div>
        <div class="rm-hero-title">Demand Forecast Explorer</div>
        <p class="rm-hero-copy">
            Evaluate historical weekly demand predictions, compare model
            performance against a naive baseline, and generate future
            demand forecasts for selected products and stores.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

MODEL_DIR = PROJECT_ROOT / "models" / "global_forecasting"
DATA_DIR = PROJECT_ROOT / "data" / "processed" / "global_forecasting"

MODEL_PATH = MODEL_DIR / "global_xgboost.json"
CONFIG_PATH = MODEL_DIR / "preprocessing_config.joblib"
METADATA_PATH = MODEL_DIR / "model_metadata.json"
DIRECT_MODEL_PATH = (
    PROJECT_ROOT / "models" / "direct_forecasting" / "direct_xgboost_h13.json"
)

TEST_DATA_PATH = DATA_DIR / "test.parquet"
HISTORY_DATA_PATH = DATA_DIR / "global_forecasting_features.parquet"
PERFORMANCE_PATH = DATA_DIR / "product_store_test_performance.csv"


# ============================================================
# LOAD MODEL AND DATA
# ============================================================

@st.cache_resource
def load_model():
    model = xgb.Booster()
    model.load_model(str(MODEL_PATH))
    return model


@st.cache_resource
def load_direct_13_model():
    model = xgb.Booster()
    model.load_model(str(DIRECT_MODEL_PATH))
    return model


@st.cache_resource
def load_preprocessing_config():
    return joblib.load(CONFIG_PATH)


@st.cache_data
def load_model_metadata():
    with open(METADATA_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


@st.cache_data
def load_product_store_performance():
    return pd.read_csv(PERFORMANCE_PATH)


@st.cache_data(show_spinner="Loading selected product-store test data...")
def load_selected_test_data(product_id, store_id):
    data = pd.read_parquet(
        TEST_DATA_PATH,
        filters=[
            ("product_id", "==", product_id),
            ("store_id", "==", store_id),
        ],
    )

    if data.empty:
        return data

    data["week_start_date"] = pd.to_datetime(data["week_start_date"])
    return data.sort_values("week_start_date").reset_index(drop=True)


@st.cache_data(show_spinner="Loading historical demand for future forecasting...")
def load_selected_history(product_id, store_id):
    data = pd.read_parquet(
        HISTORY_DATA_PATH,
        filters=[
            ("product_id", "==", product_id),
            ("store_id", "==", store_id),
        ],
    )

    if data.empty:
        return data

    data["week_start_date"] = pd.to_datetime(data["week_start_date"])
    data = data.sort_values("week_start_date").reset_index(drop=True)
    return data


# ============================================================
# FEATURE PREPROCESSING AND MODEL INFERENCE
# ============================================================

def prepare_features(data, config, model):
    numeric_features = config["numeric_features"]
    categorical_features = config["categorical_features"]

    numerical_data = data[numeric_features].copy()
    numerical_data = numerical_data.replace(
        [np.inf, -np.inf], np.nan
    ).fillna(0)

    categorical_data = data[categorical_features].copy()
    categorical_data = categorical_data.fillna("UNKNOWN")

    for column in categorical_features:
        categorical_data[column] = categorical_data[column].astype(str)

    encoded_data = pd.get_dummies(
        categorical_data,
        columns=categorical_features,
        prefix=categorical_features,
        prefix_sep="_",
        dtype=float,
    )

    features = pd.concat([numerical_data, encoded_data], axis=1)

    expected_features = model.feature_names
    if expected_features is None:
        raise ValueError(
            "The saved XGBoost model does not contain feature names."
        )

    # Reindexing ensures the exact feature order used during training.
    features = features.reindex(
        columns=expected_features,
        fill_value=0,
    )

    return features.astype(float)


def generate_predictions(data, model, config):
    features = prepare_features(data, config, model)
    dmatrix = xgb.DMatrix(
        features,
        feature_names=model.feature_names,
    )

    best_iteration = model.best_iteration
    if best_iteration is not None:
        predictions_log = model.predict(
            dmatrix,
            iteration_range=(0, best_iteration + 1),
        )
    else:
        predictions_log = model.predict(dmatrix)

    predictions = np.expm1(predictions_log)
    return np.maximum(predictions, 0)


# ============================================================
# RECURSIVE FUTURE FORECASTING
# ============================================================

def build_next_week_features(history, future_date, assumed_price):
    """
    Construct one future row using the same feature definitions
    used in the training notebook.

    All demand lags and rolling statistics use only observations
    available before the week being predicted. After prediction,
    the predicted demand is appended to history for the next step.
    """
    history = history.sort_values("week_start_date").reset_index(drop=True)

    demand = history["weekly_units_sold"].astype(float).to_numpy()
    prices = history["sell_price"].astype(float).to_numpy()

    if len(demand) < 52:
        raise ValueError(
            "At least 52 historical weekly observations are required "
            "to construct lag_52 and rolling_mean_52."
        )

    if len(prices) == 0:
        raise ValueError("No historical selling-price observations found.")

    previous_price = float(prices[-1])
    future_price = float(assumed_price)

    iso = future_date.isocalendar()
    iso_week = int(iso.week)

    row = {
        "product_id": history["product_id"].iloc[-1],
        "store_id": history["store_id"].iloc[-1],
        "state_id": history["state_id"].iloc[-1],
        "category": history["category"].iloc[-1],
        "department": history["department"].iloc[-1],
        "week_start_date": future_date,
        "sell_price": future_price,
        "lag_1": demand[-1],
        "lag_2": demand[-2],
        "lag_4": demand[-4],
        "lag_13": demand[-13],
        "lag_26": demand[-26],
        "lag_52": demand[-52],
        "rolling_mean_4": float(np.mean(demand[-4:])),
        "rolling_mean_13": float(np.mean(demand[-13:])),
        "rolling_mean_26": float(np.mean(demand[-26:])),
        "rolling_mean_52": float(np.mean(demand[-52:])),
        # pandas rolling.std() uses ddof=1 by default, matching training.
        "rolling_std_4": float(np.std(demand[-4:], ddof=1)),
        "rolling_std_13": float(np.std(demand[-13:], ddof=1)),
        "rolling_std_26": float(np.std(demand[-26:], ddof=1)),
        "price_lag_1": previous_price,
        "price_change_pct": (
            future_price / previous_price - 1
            if previous_price != 0
            else np.nan
        ),
        "iso_week": iso_week,
        "iso_year": int(iso.year),
        "month": int(future_date.month),
        "quarter": int(future_date.quarter),
        "week_sin": float(np.sin(2 * np.pi * iso_week / 52.1775)),
        "week_cos": float(np.cos(2 * np.pi * iso_week / 52.1775)),
    }

    return pd.DataFrame([row])


def generate_recursive_forecast(
    historical_data,
    periods,
    model,
    config,
    price_assumption="constant",
):
    """
    Generate multi-step forecasts recursively.

    Future predictions are fed back into the demand history.
    The current implementation holds the latest observed selling
    price constant throughout the forecast horizon.
    """
    history = historical_data.copy()
    history["week_start_date"] = pd.to_datetime(history["week_start_date"])
    history = history.sort_values("week_start_date").reset_index(drop=True)

    if history.empty:
        raise ValueError("Historical data is empty.")

    if len(history) < 52:
        raise ValueError("At least 52 historical weeks are required.")

    latest_date = pd.Timestamp(history["week_start_date"].max())
    latest_price = float(history.loc[
        history["week_start_date"] == latest_date, "sell_price"
    ].iloc[-1])

    if not np.isfinite(latest_price):
        raise ValueError("The latest selling price is not valid.")

    forecast_rows = []

    for step in range(1, periods + 1):
        future_date = latest_date + pd.Timedelta(weeks=step)

        if price_assumption == "constant":
            assumed_price = latest_price
        else:
            raise ValueError("Unsupported future price assumption.")

        future_features = build_next_week_features(
            history=history,
            future_date=future_date,
            assumed_price=assumed_price,
        )

        predicted_demand = float(
            generate_predictions(future_features, model, config)[0]
        )
        predicted_demand = max(predicted_demand, 0.0)

        forecast_rows.append(
            {
                "week_start_date": future_date,
                "forecast_horizon_week": step,
                "predicted_demand": predicted_demand,
                "assumed_sell_price": assumed_price,
            }
        )

        # Append the prediction to history. This is essential for
        # recursively constructing the next week's lag/rolling features.
        appended_row = future_features.copy()
        appended_row["weekly_units_sold"] = predicted_demand
        appended_row["sell_price"] = assumed_price
        history = pd.concat(
            [history, appended_row],
            ignore_index=True,
        )

    return pd.DataFrame(forecast_rows)


def generate_direct_13_week_forecast(historical_data, direct_model, config):
    """
    Generate one direct 13-week-ahead point forecast from the latest
    observed feature row. This is NOT a 13-step weekly forecast path.

    The direct model was trained to predict the target exactly 13 weeks
    after its forecast origin, so the latest historical row is used as
    the forecast-origin feature vector.
    """
    history = historical_data.copy()
    history["week_start_date"] = pd.to_datetime(history["week_start_date"])
    history = history.sort_values("week_start_date").reset_index(drop=True)

    if history.empty:
        raise ValueError("Historical data is empty.")

    origin_row = history.iloc[[-1]].copy()
    origin_date = pd.Timestamp(origin_row["week_start_date"].iloc[0])
    target_date = origin_date + pd.Timedelta(weeks=13)

    prediction = float(
        generate_predictions(origin_row, direct_model, config)[0]
    )
    prediction = max(prediction, 0.0)

    # Price is reported as the latest observed price for context only.
    # The direct model uses the saved origin feature vector.
    observed_prices = history["sell_price"].dropna()
    assumed_price = (
        float(observed_prices.iloc[-1]) if not observed_prices.empty else np.nan
    )

    return pd.DataFrame([
        {
            "week_start_date": target_date,
            "forecast_horizon_week": 13,
            "predicted_demand": prediction,
            "assumed_sell_price": assumed_price,
            "forecast_type": "Direct 13-week-ahead point forecast",
        }
    ])


# ============================================================
# EVALUATION METRICS
# ============================================================

def calculate_metrics(actual, predicted):
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)

    errors = actual - predicted
    mae = np.mean(np.abs(errors))
    rmse = np.sqrt(np.mean(errors ** 2))

    actual_total = np.sum(np.abs(actual))
    if actual_total > 0:
        wape = np.sum(np.abs(errors)) / actual_total * 100
    else:
        wape = np.nan

    return {"MAE": mae, "RMSE": rmse, "WAPE": wape}


# ============================================================
# CHECK REQUIRED FILES
# ============================================================

required_files = [
    MODEL_PATH,
    CONFIG_PATH,
    METADATA_PATH,
    DIRECT_MODEL_PATH,
    TEST_DATA_PATH,
    HISTORY_DATA_PATH,
    PERFORMANCE_PATH,
]

missing_files = [str(path) for path in required_files if not path.exists()]

if missing_files:
    st.error("Required project files are missing:")
    for path in missing_files:
        st.write(f"- `{path}`")
    st.stop()


# ============================================================
# LOAD ARTIFACTS
# ============================================================

try:
    model = load_model()
    direct_13_model = load_direct_13_model()
    config = load_preprocessing_config()
    metadata = load_model_metadata()
    performance = load_product_store_performance()
except Exception as error:
    st.error(f"Unable to load forecasting artifacts: {error}")
    st.stop()


# ============================================================
# MODEL INFORMATION
# ============================================================

st.subheader("Forecasting Model Overview")
st.markdown('<p class="rm-section-note">Model artifacts, feature configuration, and saved evaluation metadata.</p>', unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Model", metadata.get("model_name", "Global XGBoost"))
col2.metric("Model Features", model.num_features())
col3.metric("Best Iteration", metadata.get("best_iteration", "N/A"))
col4.metric(
    "Test WAPE",
    f"{metadata.get('test_wape_pct', 0):.2f}%",
)

with st.expander("View model details"):
    st.write("**Training period:**", metadata.get("training_period", "N/A"))
    st.write("**Validation period:**", metadata.get("validation_period", "N/A"))
    st.write("**Test period:**", metadata.get("test_period", "N/A"))
    st.write(
        "**Training sample rows:**",
        f"{metadata.get('training_sample_rows', 0):,}",
    )
    st.write(
        "**Validation sample rows:**",
        f"{metadata.get('validation_sample_rows', 0):,}",
    )

st.divider()


# ============================================================
# PRODUCT AND STORE SELECTION
# ============================================================

st.subheader("Select Product and Store")
st.markdown('<p class="rm-section-note">Choose a category, store, and product to inspect its historical test performance and future demand.</p>', unsafe_allow_html=True)

performance["category"] = performance["product_id"].str.split("_").str[0]

col1, col2, col3 = st.columns(3)
categories = sorted(performance["category"].dropna().unique().tolist())

with col1:
    selected_category = st.selectbox("Product Category", categories, help="Choose the M5 product category.")

category_data = performance[
    performance["category"] == selected_category
]

stores = sorted(category_data["store_id"].unique().tolist())

with col2:
    selected_store = st.selectbox("Store", stores, help="Choose a store within the selected category.")

store_data = category_data[
    category_data["store_id"] == selected_store
].copy()

products = sorted(store_data["product_id"].unique().tolist())

with col3:
    selected_product = st.selectbox("Product", products, help="Choose a product available in the selected store.")


# ============================================================
# LOAD SELECTED SERIES
# ============================================================

try:
    selected_data = load_selected_test_data(
        selected_product,
        selected_store,
    )
    historical_data = load_selected_history(
        selected_product,
        selected_store,
    )
except Exception as error:
    st.error(f"Unable to load selected product-store data: {error}")
    st.stop()

if selected_data.empty:
    st.warning("No test data found for this product-store combination.")
    st.stop()

if historical_data.empty:
    st.warning("No historical feature data found for this product-store combination.")
    st.stop()


# ============================================================
# RETROSPECTIVE TEST-PERIOD PREDICTIONS
# ============================================================

try:
    with st.spinner("Generating retrospective demand predictions..."):
        selected_data["xgb_prediction"] = generate_predictions(
            selected_data,
            model,
            config,
        )
except Exception as error:
    st.error(f"Retrospective prediction failed: {error}")
    st.stop()

selected_data["naive_prediction"] = selected_data["lag_1"].clip(lower=0)
selected_data["xgb_prediction"] = selected_data["xgb_prediction"].clip(lower=0)

actual = selected_data["weekly_units_sold"].to_numpy()
xgb_prediction = selected_data["xgb_prediction"].to_numpy()
naive_prediction = selected_data["naive_prediction"].to_numpy()

xgb_metrics = calculate_metrics(actual, xgb_prediction)
naive_metrics = calculate_metrics(actual, naive_prediction)


# ============================================================
# SELECTED PRODUCT PERFORMANCE
# ============================================================

st.divider()
st.subheader("Selected Product Performance")
st.markdown('<p class="rm-section-note">Actual demand and retrospective XGBoost prediction performance for the selected product-store pair.</p>', unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Actual Test Demand", f"{actual.sum():,.0f} units")
col2.metric("XGBoost Predicted Demand", f"{xgb_prediction.sum():,.1f} units")
col3.metric("XGBoost MAE", f"{xgb_metrics['MAE']:.2f}")
col4.metric(
    "XGBoost WAPE",
    (
        f"{xgb_metrics['WAPE']:.2f}%"
        if not np.isnan(xgb_metrics["WAPE"])
        else "N/A"
    ),
)


# ============================================================
# ACTUAL VS PREDICTED DEMAND
# ============================================================

st.divider()
st.subheader("Actual vs Predicted Weekly Demand")
st.markdown('<p class="rm-section-note">Compare observed demand with the XGBoost model and previous-week naive baseline.</p>', unsafe_allow_html=True)

chart_data = selected_data[
    [
        "week_start_date",
        "weekly_units_sold",
        "xgb_prediction",
        "naive_prediction",
    ]
].copy()

chart_data = chart_data.set_index("week_start_date")
chart_data.columns = [
    "Actual Demand",
    "XGBoost Forecast",
    "Naive Forecast",
]

st.line_chart(chart_data, use_container_width=True)
st.caption(
    "The naive forecast uses the previous week's actual demand (lag_1). "
    "All three series cover the same test weeks."
)


# ============================================================
# MODEL COMPARISON
# ============================================================

st.divider()
st.subheader("Model Comparison: XGBoost vs Naive Baseline")

comparison = pd.DataFrame(
    {
        "Metric": ["MAE", "RMSE", "WAPE (%)"],
        "XGBoost": [
            xgb_metrics["MAE"],
            xgb_metrics["RMSE"],
            xgb_metrics["WAPE"],
        ],
        "Naive Baseline": [
            naive_metrics["MAE"],
            naive_metrics["RMSE"],
            naive_metrics["WAPE"],
        ],
    }
)

st.dataframe(
    comparison.round(3),
    use_container_width=True,
    hide_index=True,
)

st.info(
    "A lower metric indicates better performance. Compare all three "
    "metrics rather than assuming that XGBoost is better on every measure."
)


# ============================================================
# PRE-COMPUTED PRODUCT-STORE PERFORMANCE
# ============================================================

st.subheader("Saved Product-Store Performance")

saved_metrics = store_data[
    store_data["product_id"] == selected_product
]

if not saved_metrics.empty:
    saved_metrics = saved_metrics.iloc[0]
    col1, col2, col3 = st.columns(3)
    col1.metric("Saved XGBoost WAPE", f"{saved_metrics['xgb_wape']:.2f}%")
    col2.metric("Saved Naive WAPE", f"{saved_metrics['naive_wape']:.2f}%")
    col3.metric("Zero-Sales Weeks", f"{saved_metrics['zero_sales_pct']:.2f}%")


# ============================================================
# DEMAND CHARACTERISTICS
# ============================================================

st.divider()
st.subheader("Demand Characteristics")
st.markdown('<p class="rm-section-note">Understand the selected series’ average demand, variability, and zero-sales frequency.</p>', unsafe_allow_html=True)

zero_sales_percentage = (
    (selected_data["weekly_units_sold"] == 0).mean() * 100
)
average_demand = selected_data["weekly_units_sold"].mean()
demand_std = selected_data["weekly_units_sold"].std()

col1, col2, col3 = st.columns(3)
col1.metric("Average Weekly Demand", f"{average_demand:.2f} units")
col2.metric("Demand Standard Deviation", f"{demand_std:.2f}")
col3.metric("Zero-Sales Weeks", f"{zero_sales_percentage:.2f}%")

if zero_sales_percentage <= 10:
    demand_profile = "Frequent"
elif zero_sales_percentage <= 30:
    demand_profile = "Occasional zero sales"
elif zero_sales_percentage <= 50:
    demand_profile = "Intermittent"
else:
    demand_profile = "Highly intermittent"

st.write(f"**Observed test-period demand profile:** {demand_profile}")


# ============================================================
# WEEKLY FORECAST DETAILS
# ============================================================

st.divider()
st.subheader("Weekly Forecast Details")
st.markdown('<p class="rm-section-note">A row-level view of retrospective actuals and model predictions.</p>', unsafe_allow_html=True)

display_data = selected_data[
    [
        "week_start_date",
        "weekly_units_sold",
        "xgb_prediction",
        "naive_prediction",
    ]
].copy()

display_data.columns = [
    "Week",
    "Actual Demand",
    "XGBoost Forecast",
    "Naive Forecast",
]

for column in ["Actual Demand", "XGBoost Forecast", "Naive Forecast"]:
    display_data[column] = display_data[column].round(2)

display_data["Week"] = display_data["Week"].dt.strftime("%Y-%m-%d")

st.dataframe(
    display_data,
    use_container_width=True,
    hide_index=True,
)

st.caption(
    "This section is a retrospective test-period evaluation using "
    "precomputed historical features. It is separate from the recursive "
    "future forecast below."
)


# ============================================================
# FUTURE FORECASTING: HORIZON-BASED MODEL STRATEGY
# ============================================================

st.divider()
st.header("Future Demand Forecast")
st.markdown('<p class="rm-section-note">Generate a horizon-specific forecast using the model strategy selected for 4, 8, or 13 weeks.</p>', unsafe_allow_html=True)

st.markdown(
    """
    RetailMind selects a forecasting approach based on the requested horizon:
    - **4 weeks:** Recursive XGBoost, generating a weekly forecast path.
    - **8 weeks:** Recursive XGBoost, generating a weekly forecast path.
    - **13 weeks:** Direct XGBoost, generating a single 13-week-ahead point forecast.

    The direct 13-week model is not used to generate intermediate weekly values.
    """
)

history_end_date = pd.Timestamp(historical_data["week_start_date"].max())
observed_prices = historical_data["sell_price"].dropna()
latest_price = float(observed_prices.iloc[-1]) if not observed_prices.empty else np.nan

st.write(
    f"**Latest historical week:** {history_end_date.strftime('%Y-%m-%d')}"
)
if np.isfinite(latest_price):
    st.write(f"**Latest observed selling price:** ${latest_price:.2f}")

forecast_horizon = st.selectbox(
    "Forecast horizon",
    options=[4, 8, 13],
    format_func=lambda value: f"{value} weeks",
    key="future_forecast_horizon",
)

if forecast_horizon in (4, 8):
    selected_forecast_model_label = "Recursive XGBoost"
    st.info(
        f"Selected model: {selected_forecast_model_label}. "
        "The model predicts each week and feeds predictions into the "
        "next week's lag and rolling features. The latest observed selling "
        "price is held constant throughout the forecast."
    )
else:
    selected_forecast_model_label = "Direct XGBoost (13-week model)"
    st.info(
        "Selected model: Direct XGBoost (13-week model). It predicts demand "
        "at the single target date 13 weeks after the latest historical week. "
        "It does not generate forecasts for weeks 1–12."
    )

if st.button("Generate Future Forecast", type="primary"):
    try:
        with st.spinner(
            f"Generating {forecast_horizon}-week forecast using "
            f"{selected_forecast_model_label}..."
        ):
            if forecast_horizon in (4, 8):
                future_forecast = generate_recursive_forecast(
                    historical_data=historical_data,
                    periods=forecast_horizon,
                    model=model,
                    config=config,
                    price_assumption="constant",
                )
                future_forecast["forecast_type"] = "Recursive weekly forecast"
            else:
                future_forecast = generate_direct_13_week_forecast(
                    historical_data=historical_data,
                    direct_model=direct_13_model,
                    config=config,
                )

        st.session_state["future_forecast_result"] = future_forecast
        st.session_state["future_forecast_product"] = selected_product
        st.session_state["future_forecast_store"] = selected_store
        st.session_state["future_forecast_result_horizon"] = forecast_horizon
        st.session_state["future_forecast_model_label"] = selected_forecast_model_label

    except Exception as error:
        st.error(f"Future forecast generation failed: {error}")
        st.session_state.pop("future_forecast_result", None)


forecast_result = st.session_state.get("future_forecast_result")
forecast_matches_selection = (
    forecast_result is not None
    and st.session_state.get("future_forecast_product") == selected_product
    and st.session_state.get("future_forecast_store") == selected_store
    and st.session_state.get("future_forecast_result_horizon") == forecast_horizon
    and st.session_state.get("future_forecast_model_label") == selected_forecast_model_label
)

if forecast_matches_selection:
    st.subheader("Future Forecast Results")
    st.write(f"**Selected forecasting model:** {selected_forecast_model_label}")

    if forecast_horizon in (4, 8):
        total_forecast_demand = forecast_result["predicted_demand"].sum()
        average_forecast_demand = forecast_result["predicted_demand"].mean()
        peak_week = forecast_result.loc[
            forecast_result["predicted_demand"].idxmax()
        ]

        col1, col2, col3 = st.columns(3)
        col1.metric(
            f"Total Forecast Demand ({forecast_horizon} weeks)",
            f"{total_forecast_demand:,.1f} units",
        )
        col2.metric(
            "Average Weekly Forecast",
            f"{average_forecast_demand:,.2f} units",
        )
        col3.metric(
            "Highest Forecast Week",
            f"{peak_week['predicted_demand']:,.2f} units",
        )

        historical_chart = historical_data[
            ["week_start_date", "weekly_units_sold"]
        ].tail(26).copy()
        historical_chart = historical_chart.rename(
            columns={"weekly_units_sold": "Historical Demand"}
        ).set_index("week_start_date")

        future_chart = forecast_result[
            ["week_start_date", "predicted_demand"]
        ].rename(
            columns={"predicted_demand": "Future Forecast"}
        ).set_index("week_start_date")

        combined_chart = pd.concat([historical_chart, future_chart], axis=1)
        st.subheader("Historical Demand and Future Forecast")
        st.line_chart(combined_chart, use_container_width=True)

    else:
        direct_prediction = float(forecast_result["predicted_demand"].iloc[0])
        target_date = pd.Timestamp(forecast_result["week_start_date"].iloc[0])

        col1, col2 = st.columns(2)
        col1.metric("13-Week-Ahead Predicted Demand", f"{direct_prediction:,.2f} units")
        col2.metric("Forecast Target Date", target_date.strftime("%Y-%m-%d"))

        st.caption(
            "This is one direct point forecast for the 13-week target date. "
            "No weekly path for the intervening 12 weeks is generated by this model."
        )

        historical_chart = historical_data[
            ["week_start_date", "weekly_units_sold"]
        ].tail(26).copy()
        historical_chart = historical_chart.rename(
            columns={"weekly_units_sold": "Historical Demand"}
        ).set_index("week_start_date")

        direct_point = pd.DataFrame(
            {"Direct 13-week Forecast": [direct_prediction]},
            index=[target_date],
        )
        combined_chart = pd.concat([historical_chart, direct_point], axis=1)
        st.subheader("Historical Demand and 13-Week-Ahead Point Forecast")
        st.line_chart(combined_chart, use_container_width=True)

    forecast_display = forecast_result.copy()
    forecast_display["week_start_date"] = (
        pd.to_datetime(forecast_display["week_start_date"]).dt.strftime("%Y-%m-%d")
    )
    forecast_display = forecast_display.rename(
        columns={
            "week_start_date": "Forecast Week",
            "forecast_horizon_week": "Horizon Week",
            "predicted_demand": "Predicted Demand (units)",
            "assumed_sell_price": "Reference Selling Price ($)",
            "forecast_type": "Forecast Type",
        }
    )

    for column in ["Predicted Demand (units)", "Reference Selling Price ($)"]:
        if column in forecast_display.columns:
            forecast_display[column] = forecast_display[column].round(2)

    st.subheader("Forecast Details")
    st.dataframe(
        forecast_display,
        use_container_width=True,
        hide_index=True,
    )

    csv_data = forecast_result.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Future Forecast CSV",
        data=csv_data,
        file_name=(
            f"forecast_{selected_product}_{selected_store}_"
            f"{forecast_horizon}_weeks.csv"
        ),
        mime="text/csv",
    )

    st.warning(
        "Historical M5 data ends in April 2016. These forecasts extend the "
        "historical dataset and are portfolio demonstrations, not current "
        "retail operational forecasts. The XGBoost models showed systematic "
        "underforecasting in historical backtests; forecasts should not be "
        "treated as guaranteed demand or inventory requirements."
    )
else:
    st.caption(
        "Choose a forecast horizon and select **Generate Future Forecast** "
        "to view the model-selected forecast."
    )
