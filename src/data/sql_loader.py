
import os

import pandas as pd
import pyodbc


# ============================================================
# DATABASE CONFIGURATION
# ============================================================

SQL_SERVER = os.getenv(
    "RETAILMIND_SQL_SERVER",
    r"KP-AcerNitro\SQLEXPRESS"
)

SQL_DATABASE = os.getenv(
    "RETAILMIND_SQL_DATABASE",
    "RetailMindDB"
)

SQL_DRIVER = os.getenv(
    "RETAILMIND_SQL_DRIVER",
    "ODBC Driver 18 for SQL Server"
)


# ============================================================
# CONNECTION
# ============================================================

def get_sql_connection():
    """
    Create a SQL Server connection using Windows Authentication.
    """

    connection_string = (
        f"DRIVER={{{SQL_DRIVER}}};"
        f"SERVER={SQL_SERVER};"
        f"DATABASE={SQL_DATABASE};"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )

    return pyodbc.connect(
        connection_string,
        timeout=10
    )


# ============================================================
# CONNECTION VALIDATION
# ============================================================

def test_sql_connection():
    """
    Validate SQL Server connectivity and database selection.
    """

    connection = get_sql_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                DB_NAME() AS database_name,
                @@SERVERNAME AS server_name
        """)

        row = cursor.fetchone()

        return {
            "connected": True,
            "database": row.database_name,
            "server": row.server_name
        }

    finally:
        connection.close()


# ============================================================
# SALES KPI SUMMARY
# ============================================================

def load_sales_kpis():
    """
    Retrieve overall retail sales KPIs.
    Aggregation is performed inside SQL Server.
    """

    query = """
        SELECT
            COUNT_BIG(*) AS total_fact_rows,

            COUNT(DISTINCT f.ProductKey)
                AS unique_products,

            COUNT(DISTINCT f.StoreKey)
                AS unique_stores,

            COUNT(DISTINCT f.WeekKey)
                AS unique_weeks,

            SUM(f.weekly_units_sold)
                AS total_units_sold,

            SUM(f.weekly_revenue)
                AS total_revenue,

            AVG(
                CAST(f.weekly_revenue AS FLOAT)
            ) AS average_row_revenue

        FROM dbo.FactWeeklySales f;
    """

    connection = get_sql_connection()

    try:

        result = pd.read_sql_query(
            query,
            connection
        )

        return result.iloc[0].to_dict()

    finally:
        connection.close()


# ============================================================
# REVENUE BY CATEGORY
# ============================================================

def load_revenue_by_category():
    """
    Aggregate revenue and units sold by product category.
    """

    query = """
        SELECT
            p.cat_id AS category,

            SUM(f.weekly_units_sold)
                AS total_units_sold,

            SUM(f.weekly_revenue)
                AS total_revenue,

            COUNT(DISTINCT f.ProductKey)
                AS unique_products

        FROM dbo.FactWeeklySales f

        INNER JOIN dbo.DimProduct p
            ON f.ProductKey = p.ProductKey

        GROUP BY
            p.cat_id

        ORDER BY
            total_revenue DESC;
    """

    connection = get_sql_connection()

    try:

        return pd.read_sql_query(
            query,
            connection
        )

    finally:
        connection.close()


# ============================================================
# REVENUE BY STORE
# ============================================================

def load_revenue_by_store():
    """
    Aggregate revenue and units sold by store.
    """

    query = """
        SELECT
            s.store_id,

            s.state_id,

            SUM(f.weekly_units_sold)
                AS total_units_sold,

            SUM(f.weekly_revenue)
                AS total_revenue

        FROM dbo.FactWeeklySales f

        INNER JOIN dbo.DimStore s
            ON f.StoreKey = s.StoreKey

        GROUP BY
            s.store_id,
            s.state_id

        ORDER BY
            total_revenue DESC;
    """

    connection = get_sql_connection()

    try:

        return pd.read_sql_query(
            query,
            connection
        )

    finally:
        connection.close()


# ============================================================
# WEEKLY REVENUE TREND
# ============================================================

def load_weekly_revenue():
    """
    Aggregate revenue and units sold by week.
    """

    query = """
        SELECT
            w.WeekKey,

            w.week_start_date,

            w.week_end_date,

            w.observed_days,

            SUM(f.weekly_units_sold)
                AS total_units_sold,

            SUM(f.weekly_revenue)
                AS total_revenue

        FROM dbo.FactWeeklySales f

        INNER JOIN dbo.DimWeek w
            ON f.WeekKey = w.WeekKey

        GROUP BY
            w.WeekKey,
            w.week_start_date,
            w.week_end_date,
            w.observed_days

        ORDER BY
            w.week_start_date;
    """

    connection = get_sql_connection()

    try:

        result = pd.read_sql_query(
            query,
            connection
        )

        result["week_start_date"] = pd.to_datetime(
            result["week_start_date"]
        )

        result["week_end_date"] = pd.to_datetime(
            result["week_end_date"]
        )

        return result

    finally:
        connection.close()


# ============================================================
# REVENUE BY CATEGORY AND STORE
# ============================================================

def load_category_store_performance():
    """
    Retrieve category-level revenue for each store.
    """

    query = """
        SELECT
            p.cat_id AS category,

            s.store_id,

            s.state_id,

            SUM(f.weekly_units_sold)
                AS total_units_sold,

            SUM(f.weekly_revenue)
                AS total_revenue

        FROM dbo.FactWeeklySales f

        INNER JOIN dbo.DimProduct p
            ON f.ProductKey = p.ProductKey

        INNER JOIN dbo.DimStore s
            ON f.StoreKey = s.StoreKey

        GROUP BY
            p.cat_id,
            s.store_id,
            s.state_id

        ORDER BY
            p.cat_id,
            total_revenue DESC;
    """

    connection = get_sql_connection()

    try:

        return pd.read_sql_query(
            query,
            connection
        )

    finally:
        connection.close()
