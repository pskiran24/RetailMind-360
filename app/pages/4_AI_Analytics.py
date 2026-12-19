
"""
RetailMind-360 | AI Analytics Workspace

Natural-language analytics powered by:
Gemini -> SQLValidator -> SQLExecutor -> SQL Server
"""

import sys
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px

# ============================================================
# 1. PROJECT PATH AND IMPORTS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.text_to_sql.retailmind_agent import (
    RetailMindAgent,
    AgentResponse
)


# ============================================================
# 2. PAGE STYLING
# ============================================================

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.8rem;
        padding-bottom: 3rem;
        max-width: 1450px;
    }

    .ai-eyebrow {
        color: #64748B;
        font-size: 0.76rem;
        font-weight: 750;
        letter-spacing: 0.13em;
        text-transform: uppercase;
        margin-bottom: 0.35rem;
    }

    .ai-intro {
        color: #526174;
        font-size: 1.02rem;
        line-height: 1.65;
        max-width: 920px;
        margin-top: -0.35rem;
        margin-bottom: 0.6rem;
    }

    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 13px;
        padding: 15px 17px;
        box-shadow: 0 2px 8px rgba(20, 43, 69, 0.035);
    }

    div[data-testid="stMetricLabel"] {
        color: #64748B;
        font-weight: 600;
    }

    div[data-testid="stMetricValue"] {
        color: #142B45;
        font-weight: 750;
    }

    div[data-testid="stTextArea"] textarea,
    div[data-testid="stSelectbox"] > div > div {
        border-radius: 10px;
    }

    div.stButton > button,
    div[data-testid="stFormSubmitButton"] button,
    div[data-testid="stDownloadButton"] button {
        border-radius: 9px;
        font-weight: 650;
        min-height: 2.55rem;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid #E2E8F0;
        border-radius: 11px;
        overflow: hidden;
    }

    div[data-testid="stAlert"] {
        border-radius: 10px;
    }

    .ai-section-note {
        color: #64748B;
        font-size: 0.91rem;
        margin-top: -0.55rem;
        margin-bottom: 0.8rem;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# 3. SESSION STATE
# ============================================================

if "retailmind_agent" not in st.session_state:

    try:
        st.session_state.retailmind_agent = RetailMindAgent()
        st.session_state.agent_init_error = None

    except Exception as error:
        st.session_state.retailmind_agent = None
        st.session_state.agent_init_error = str(error)


if "ai_query_history" not in st.session_state:
    st.session_state.ai_query_history = []


if "ai_latest_response" not in st.session_state:
    st.session_state.ai_latest_response = None


if "ai_question" not in st.session_state:
    st.session_state.ai_question = ""


# ============================================================
# 4. HEADER
# ============================================================

st.markdown(
    '<div class="ai-eyebrow">RETAILMIND-360  /  FORECASTING & ANALYTICS</div>',
    unsafe_allow_html=True
)
st.title("AI Analytics Workspace")
st.markdown(
    """
    <div class="ai-intro">
        Ask business questions in natural language, generate validated SQL,
        explore retail performance, and turn database results into visual insights.
    </div>
    """,
    unsafe_allow_html=True
)
st.caption(
    "Gemini-powered analytics  ·  SQL Server  ·  Validated read-only queries"
)


# ============================================================
# 5. CONNECTION STATUS
# ============================================================

if st.session_state.agent_init_error:

    st.error(
        "AI Analytics initialization failed. "
        f"{st.session_state.agent_init_error}"
    )

    st.stop()


# ============================================================
# 6. EXAMPLE QUESTIONS
# ============================================================

st.divider()

st.subheader("Explore your retail data")
st.markdown(
    '<div class="ai-section-note">Start with a suggested question or write your own query in plain English.</div>',
    unsafe_allow_html=True
)

example_questions = [
    "Show total revenue by product category, ordered from highest to lowest revenue.",
    "Which stores generate the highest revenue?",
    "Show weekly revenue trends.",
    "Show total units sold by product category.",
    "Calculate weighted average selling price by category."
]

selected_example = st.selectbox(
    "Try a suggested business question",
    options=["Choose an example..."] + example_questions,
    label_visibility="collapsed"
)

if selected_example != "Choose an example...":
    st.session_state.ai_question = selected_example


# ============================================================
# 7. NATURAL LANGUAGE QUERY WORKSPACE
# ============================================================

st.subheader("Ask your question")
st.markdown(
    '<div class="ai-section-note">Your question is interpreted by Gemini, checked by the SQL validator, and executed against the approved read-only database schema.</div>',
    unsafe_allow_html=True
)

with st.form("retailmind_ai_query_form"):

    question = st.text_area(
        "Business question",
        key="ai_question",
        height=115,
        placeholder=(
            "Example: Show the top 10 products by total "
            "units sold across all stores..."
        ),
        label_visibility="collapsed"
    )

    submitted = st.form_submit_button(
        "Generate insights",
        type="primary",
        use_container_width=True
    )


# ============================================================
# 8. EXECUTE QUERY
# ============================================================

if submitted:

    if not question or not question.strip():

        st.warning("Please enter a business question.")

    else:

        with st.spinner(
            "Understanding your question and querying RetailMindDB..."
        ):

            response = st.session_state.retailmind_agent.ask(
                question.strip()
            )

        st.session_state.ai_latest_response = response

        history_item = {
            "question": response.question,
            "status": response.status,
            "sql": response.generated_sql,
            "message": response.message,
            "result": (
                response.result.copy()
                if response.result is not None
                else None
            )
        }

        st.session_state.ai_query_history.insert(
            0,
            history_item
        )

        # Keep the latest 20 queries in this session.
        st.session_state.ai_query_history = (
            st.session_state.ai_query_history[:20]
        )


# ============================================================
# 9. DISPLAY QUERY RESPONSE
# ============================================================

response = st.session_state.ai_latest_response

if response is not None:

    st.divider()

    st.subheader("Query execution report")
    st.markdown(
        '<div class="ai-section-note">Review the generated SQL, inspect the returned data, and explore an automatically detected visualization.</div>',
        unsafe_allow_html=True
    )

    if response.status == "success":

        st.success(
            "Query validated and executed successfully."
        )

        result = response.result

        if result is None:

            st.warning("The query returned no result object.")

        else:

            # ------------------------------------------------
            # KPI CARDS
            # ------------------------------------------------

            metric1, metric2, metric3 = st.columns(3)

            metric1.metric(
                "Query Status",
                "Successful",
                help="SQL validation and database execution completed."
            )

            metric2.metric(
                "Rows Returned",
                f"{len(result):,}"
            )

            metric3.metric(
                "Result Columns",
                f"{len(result.columns):,}"
            )

            if result.attrs.get("truncated", False):

                st.warning(
                    "The result was truncated to the configured "
                    f"limit of {result.attrs.get('max_rows', 1000):,} rows."
                )

            # ------------------------------------------------
            # GENERATED SQL
            # ------------------------------------------------

            with st.expander(
                "View generated SQL",
                expanded=True
            ):

                st.caption(
                    "Gemini-generated SQL Server query. "
                    "The query passed application validation."
                )

                st.code(
                    response.generated_sql or "",
                    language="sql"
                )

                st.download_button(
                    "Download SQL",
                    data=response.generated_sql or "",
                    file_name="retailmind_generated_query.sql",
                    mime="text/plain"
                )

            # ------------------------------------------------
            # RESULT VISUALIZATION
            # ------------------------------------------------

            st.subheader("Data visualization")

            chart_data_source = result.copy()

            # Convert SQL Server Decimal, numeric strings and
            # other numeric-compatible object columns.
            for column in chart_data_source.columns:

                if pd.api.types.is_bool_dtype(chart_data_source[column]):
                    continue

                if pd.api.types.is_numeric_dtype(chart_data_source[column]):
                    continue

                converted = pd.to_numeric(
                    chart_data_source[column],
                    errors="coerce"
                )

                non_null_count = (
                    chart_data_source[column].notna().sum()
                )

                if (
                    non_null_count > 0
                    and converted.notna().sum() == non_null_count
                ):

                    chart_data_source[column] = converted

            # Identify numeric columns.
            numeric_columns = [
                column
                for column in chart_data_source.columns
                if (
                    pd.api.types.is_numeric_dtype(
                        chart_data_source[column]
                    )
                    and not pd.api.types.is_bool_dtype(
                        chart_data_source[column]
                    )
                )
            ]

            # Identify categorical columns.
            categorical_columns = []

            for column in chart_data_source.columns:

                if column in numeric_columns:
                    continue

                if chart_data_source[column].nunique(
                    dropna=True
                ) > 1:

                    categorical_columns.append(column)

            # ------------------------------------------------
            # CHART DETECTION DIAGNOSTICS
            # ------------------------------------------------

            with st.expander("Chart detection diagnostics"):

                st.write("Column data types:")

                st.write({
                    str(column): str(dtype)
                    for column, dtype in chart_data_source.dtypes.items()
                })

                st.write(
                    "Detected numeric columns:",
                    numeric_columns
                )

                st.write(
                    "Detected categorical columns:",
                    categorical_columns
                )

            # ------------------------------------------------
            # CHART CONTROLS AND VISUALIZATION
            # ------------------------------------------------

            if (
                not chart_data_source.empty
                and numeric_columns
                and categorical_columns
            ):

                chart_col1, chart_col2, chart_col3 = st.columns(3)

                with chart_col1:

                    chart_dimension = st.selectbox(
                        "Category / X-axis",
                        categorical_columns,
                        key="ai_chart_dimension"
                    )

                with chart_col2:

                    chart_measure = st.selectbox(
                        "Metric / Y-axis",
                        numeric_columns,
                        key="ai_chart_measure"
                    )

                with chart_col3:

                    chart_type = st.selectbox(
                        "Visualization",
                        ["Bar chart", "Line chart"],
                        key="ai_chart_type"
                    )

                selected_chart_data = chart_data_source[
                    [chart_dimension, chart_measure]
                ].dropna()

                if not selected_chart_data.empty:

                    if chart_type == "Line chart":

                        figure = px.line(
                            selected_chart_data,
                            x=chart_dimension,
                            y=chart_measure,
                            markers=True,
                            template="plotly_white"
                        )

                    else:

                        figure = px.bar(
                            selected_chart_data,
                            x=chart_dimension,
                            y=chart_measure,
                            text=chart_measure,
                            template="plotly_white"
                        )

                    figure.update_traces(
                        texttemplate="%{y:,.2s}",
                        textposition="outside",
                        hovertemplate=(
                            "%{x}<br>"
                            + chart_measure.replace("_", " ").title()
                            + ": %{y:,.2f}<extra></extra>"
                        )
                    )

                    figure.update_layout(
                        height=450,
                        colorway=["#245B83", "#C49A5A", "#6B8F71", "#8A78A8"],
                        showlegend=False,
                        margin=dict(
                            l=20,
                            r=20,
                            t=45,
                            b=40
                        ),
                        font=dict(
                            family="Arial",
                            size=12
                        ),
                        xaxis_title=chart_dimension.replace(
                            "_", " "
                        ).title(),
                        yaxis_title=chart_measure.replace(
                            "_", " "
                        ).title(),
                        title=dict(
                            text=(
                                f"{chart_measure.replace('_', ' ').title()} "
                                f"by {chart_dimension.replace('_', ' ').title()}"
                            ),
                            x=0.02
                        )
                    )

                    st.plotly_chart(
                        figure,
                        use_container_width=True
                    )

                else:

                    st.info(
                        "No valid data points are available for this chart."
                    )

            else:

                st.warning(
                    "Automatic chart detection could not identify "
                    "both a categorical dimension and a numeric metric. "
                    "Open Chart detection diagnostics to inspect the columns."
                )

            # ------------------------------------------------
            # RESULT TABLE
            # ------------------------------------------------

            st.subheader("Query results")

            st.dataframe(
                result,
                use_container_width=True,
                hide_index=True
            )

            csv_data = result.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                "Download results as CSV",
                data=csv_data,
                file_name="retailmind_query_results.csv",
                mime="text/csv",
                use_container_width=True
            )

    elif response.status == "unsupported":

        st.warning(
            "This business question cannot currently be answered "
            "using the approved RetailMind database schema."
        )

        st.write(response.message)

    elif response.status == "validation_error":

        st.error(
            "The generated SQL did not pass security validation."
        )

        st.write(response.message)

        st.warning("The query was not executed.")

    elif response.status == "execution_error":

        st.error("Database execution failed.")

        st.write(response.message)

    else:

        st.error("Unable to process the business question.")

        st.write(response.message)

    # --------------------------------------------------------
    # BUSINESS SCOPE DISCLAIMER
    # --------------------------------------------------------

    st.caption(
        "Analytics are based on recorded historical sales data. "
        "Revenue represents sales revenue, not profit or margin."
    )


# ============================================================
# 10. QUERY HISTORY
# ============================================================

st.divider()

with st.expander(
    f"Query history ({len(st.session_state.ai_query_history)})",
    expanded=False
):

    if not st.session_state.ai_query_history:

        st.caption(
            "Your questions will appear here during this session."
        )

    else:

        for index, item in enumerate(
            st.session_state.ai_query_history
        ):

            with st.container(border=True):

                history_col1, history_col2 = st.columns([5, 1])

                with history_col1:

                    st.markdown(
                        f"**{item['question']}**"
                    )

                with history_col2:

                    if item["status"] == "success":
                        st.success("Success")
                    else:
                        st.warning(item["status"])

                if st.button(
                    "View previous query",
                    key=f"history_view_{index}"
                ):

                    st.session_state.ai_latest_response = AgentResponse(
                        question=item["question"],
                        status=item["status"],
                        generated_sql=item["sql"],
                        result=(
                            item["result"].copy()
                            if item["result"] is not None
                            else None
                        ),
                        message=item["message"]
                    )

                    st.rerun()


# ============================================================
# 11. FOOTER
# ============================================================

st.divider()

footer_col1, footer_col2 = st.columns(2)

with footer_col1:

    st.caption(
        "**RETAILMIND-360**  |  AI Analytics"
    )

with footer_col2:

    st.caption(
        "Gemini-powered natural-language retail analytics"
    )
