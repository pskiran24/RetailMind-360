
from src.data.sql_loader import (
    test_sql_connection,
    load_sales_kpis,
    load_revenue_by_category,
    load_revenue_by_store,
    load_weekly_revenue,
    load_category_store_performance
)


def main():

    print("\n" + "=" * 60)
    print("RETAILMIND-360 SQL SERVER VALIDATION")
    print("=" * 60)

    # Connection
    connection = test_sql_connection()

    print("\nCONNECTION:")
    print(connection)

    # Overall KPIs
    kpis = load_sales_kpis()

    print("\nSALES KPIs:")
    for key, value in kpis.items():
        print(f"{key}: {value}")

    # Category performance
    category = load_revenue_by_category()

    print("\nREVENUE BY CATEGORY:")
    print(category.to_string(index=False))

    # Store performance
    store = load_revenue_by_store()

    print("\nREVENUE BY STORE:")
    print(store.to_string(index=False))

    # Weekly revenue
    weekly = load_weekly_revenue()

    print("\nWEEKLY REVENUE:")
    print(weekly.head().to_string(index=False))

    print("\nWeekly rows:", len(weekly))

    # Category-store performance
    category_store = load_category_store_performance()

    print("\nCATEGORY-STORE PERFORMANCE:")
    print(category_store.head(10).to_string(index=False))

    print("\n" + "=" * 60)
    print("SQL VALIDATION COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()
