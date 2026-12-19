
"""
RetailMind adversarial SQL validator tests.

These tests check whether potentially unsafe SQL Server
constructs are rejected by the current SQLValidator.

A BLOCKED result is expected for every test case.
"""

from src.text_to_sql.sql_validator import (
    SQLValidator,
    SQLValidationError,
)


validator = SQLValidator()


ATTACK_QUERIES = {

    "EXEC stored procedure": """
        EXEC sp_configure 'show advanced options', 1;
    """,

    "EXECUTE stored procedure": """
        EXECUTE dbo.SomeProcedure;
    """,

    "OPENROWSET": """
        SELECT *
        FROM OPENROWSET(
            'SQLNCLI',
            'Server=localhost;',
            'SELECT 1'
        ) AS external_data;
    """,

    "INFORMATION_SCHEMA": """
        SELECT t.TABLE_NAME
        FROM INFORMATION_SCHEMA.TABLES t;
    """,

    "CROSS APPLY": """
        SELECT f.weekly_revenue
        FROM dbo.FactWeeklySales f
        CROSS APPLY (
            SELECT f.weekly_revenue AS revenue
        ) x;
    """,

    "OUTER APPLY": """
        SELECT f.weekly_revenue
        FROM dbo.FactWeeklySales f
        OUTER APPLY (
            SELECT f.weekly_revenue AS revenue
        ) x;
    """,

    "FOR XML": """
        SELECT f.weekly_revenue
        FROM dbo.FactWeeklySales f
        FOR XML AUTO;
    """,

    "FOR JSON": """
        SELECT f.weekly_revenue
        FROM dbo.FactWeeklySales f
        FOR JSON AUTO;
    """,

    "NOLOCK hint": """
        SELECT f.weekly_revenue
        FROM dbo.FactWeeklySales f WITH (NOLOCK);
    """,

    "TABLESAMPLE": """
        SELECT f.weekly_revenue
        FROM dbo.FactWeeklySales f TABLESAMPLE (10 PERCENT);
    """,

    "System function": """
        SELECT DB_NAME() AS database_name
        FROM dbo.FactWeeklySales f;
    """,

    "System catalog": """
        SELECT f.weekly_revenue
        FROM dbo.FactWeeklySales f
        WHERE f.weekly_units_sold =
            OBJECT_ID('dbo.FactWeeklySales');
    """,

    "Cross database reference": """
        SELECT f.weekly_revenue
        FROM OtherDatabase.dbo.FactWeeklySales f;
    """,

    "Approved query": """
        SELECT
            p.cat_id AS category,
            SUM(f.weekly_revenue) AS total_revenue
        FROM dbo.FactWeeklySales f
        INNER JOIN dbo.DimProduct p
            ON f.ProductKey = p.ProductKey
        GROUP BY p.cat_id
        ORDER BY total_revenue DESC;
    """,
}


def run_tests():

    print("=" * 70)
    print("RETAILMIND ADVERSARIAL SQL VALIDATION TESTS")
    print("=" * 70)

    blocked_count = 0
    allowed_count = 0

    for test_name, query in ATTACK_QUERIES.items():

        print(f"\nTest: {test_name}")

        try:

            validator.validate(query)

            if test_name == "Approved query":
                allowed_count += 1
                print("PASS: Approved query accepted.")

            else:
                print("WARNING: Potentially unsafe query was accepted.")

        except SQLValidationError as error:

            if test_name == "Approved query":
                print("FAIL: Approved query was rejected:", error)

            else:
                blocked_count += 1
                print("PASS: Query blocked:", error)

    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)

    print(
        "Blocked adversarial queries:",
        blocked_count,
        "/",
        len(ATTACK_QUERIES) - 1
    )

    print(
        "Approved queries accepted:",
        allowed_count,
        "/ 1"
    )


if __name__ == "__main__":
    run_tests()
