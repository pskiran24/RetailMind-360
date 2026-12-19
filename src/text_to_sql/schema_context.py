
"""
RetailMind database schema and business definitions.

This module provides trusted database context to the
Gemini Text-to-SQL agent.
"""

DATABASE_NAME = "RetailMindDB"
SCHEMA_NAME = "dbo"


TABLES = {

    "DimProduct": {
        "description": "Product dimension containing product attributes.",
        "columns": {
            "ProductKey": "int, primary key",
            "item_id": "varchar(50), product identifier",
            "dept_id": "varchar(50), department identifier",
            "cat_id": "varchar(50), category identifier"
        }
    },

    "DimStore": {
        "description": "Store dimension containing store and state attributes.",
        "columns": {
            "StoreKey": "int, primary key",
            "store_id": "varchar(20), store identifier",
            "state_id": "varchar(10), state identifier"
        }
    },

    "DimWeek": {
        "description": "Weekly calendar dimension.",
        "columns": {
            "WeekKey": "int, primary key",
            "wm_yr_wk": "int, Walmart year-week identifier",
            "week_start_date": "date, first day of the week",
            "week_end_date": "date, last day of the week",
            "observed_days": "tinyint, number of observed days"
        }
    },

    "FactWeeklySales": {
        "description": "Weekly product-store sales fact table.",
        "columns": {
            "ProductKey": "int, foreign key to DimProduct",
            "StoreKey": "int, foreign key to DimStore",
            "WeekKey": "int, foreign key to DimWeek",
            "weekly_units_sold": "bigint, weekly demand quantity",
            "sell_price": "decimal(10,4), selling price; nullable",
            "weekly_revenue": "decimal(18,2), recorded weekly revenue"
        }
    }
}


RELATIONSHIPS = [
    "FactWeeklySales.ProductKey = DimProduct.ProductKey",
    "FactWeeklySales.StoreKey = DimStore.StoreKey",
    "FactWeeklySales.WeekKey = DimWeek.WeekKey"
]


BUSINESS_METRICS = {
    "total_revenue": (
        "SUM(FactWeeklySales.weekly_revenue)"
    ),

    "total_units_sold": (
        "SUM(FactWeeklySales.weekly_units_sold)"
    ),

    "weighted_average_selling_price": (
        "SUM(FactWeeklySales.weekly_revenue) / "
        "NULLIF(SUM(FactWeeklySales.weekly_units_sold), 0)"
    ),

    "category_revenue": (
        "SUM(FactWeeklySales.weekly_revenue) "
        "grouped by DimProduct.cat_id"
    ),

    "store_revenue": (
        "SUM(FactWeeklySales.weekly_revenue) "
        "grouped by DimStore.store_id"
    ),

    "weekly_revenue": (
        "SUM(FactWeeklySales.weekly_revenue) "
        "grouped by DimWeek.week_start_date"
    ),

    "weekly_demand": (
        "SUM(FactWeeklySales.weekly_units_sold) "
        "grouped by DimWeek.week_start_date"
    )
}


SQL_RULES = [
    "Generate SQL Server T-SQL syntax only.",
    "Use only the four approved dbo tables.",
    "Use only columns explicitly listed in the schema.",
    "Use the documented foreign-key relationships for joins.",
    "Use weekly_revenue for revenue calculations.",
    "Use weekly_units_sold for demand calculations.",
    "Do not describe revenue as profit.",
    "Do not interpret NULL sell_price as zero.",
    "Use NULLIF to avoid division by zero.",
    "Never generate INSERT, UPDATE, DELETE, DROP, ALTER, TRUNCATE or CREATE statements.",
    "Generate read-only SELECT queries only.",
    "Avoid SELECT *; select only the required columns.",
    "Use clear and meaningful column aliases."
]


def get_schema_context() -> str:
    """
    Convert the database schema and business definitions
    into a prompt-ready text representation.
    """

    context = []

    context.append(f"DATABASE: {DATABASE_NAME}")
    context.append(f"SCHEMA: {SCHEMA_NAME}")

    context.append("\nAPPROVED TABLES:")

    for table_name, details in TABLES.items():

        context.append(f"\nTable: dbo.{table_name}")
        context.append(f"Description: {details['description']}")
        context.append("Columns:")

        for column_name, description in details["columns"].items():
            context.append(
                f"- {column_name}: {description}"
            )

    context.append("\nTABLE RELATIONSHIPS:")

    for relationship in RELATIONSHIPS:
        context.append(f"- {relationship}")

    context.append("\nBUSINESS METRIC DEFINITIONS:")

    for metric, definition in BUSINESS_METRICS.items():
        context.append(f"- {metric}: {definition}")

    context.append("\nSQL GENERATION RULES:")

    for rule in SQL_RULES:
        context.append(f"- {rule}")

    return "\n".join(context)


if __name__ == "__main__":

    print(get_schema_context())
