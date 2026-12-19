
"""
Security tests for RetailMind SQL Executor.

These tests verify that unsafe SQL is rejected
before a database connection is established.
"""

from unittest.mock import patch

from src.text_to_sql.sql_executor import (
    SQLExecutor,
    SQLExecutionError,
)


def test_valid_query_reaches_database():

    executor = SQLExecutor()

    query = """
    SELECT SUM(f.weekly_revenue) AS total_revenue
    FROM dbo.FactWeeklySales AS f;
"""

    with patch.object(
        executor,
        "_get_connection"
    ) as mock_connection:

        # Prevent actual database execution.
        mock_connection.side_effect = RuntimeError(
            "Connection reached"
        )

        try:
            executor.execute_query(query)

        except RuntimeError as error:
            assert str(error) == "Connection reached"

        mock_connection.assert_called_once()

    print("PASS: Valid SQL passed validation.")


def test_delete_is_blocked_before_connection():

    executor = SQLExecutor()

    query = """
        DELETE FROM dbo.FactWeeklySales;
    """

    with patch.object(
        executor,
        "_get_connection"
    ) as mock_connection:

        try:
            executor.execute_query(query)

            raise AssertionError(
                "DELETE query was not blocked."
            )

        except SQLExecutionError as error:
            print("PASS: DELETE blocked:", error)

        mock_connection.assert_not_called()


def test_update_is_blocked_before_connection():

    executor = SQLExecutor()

    query = """
        UPDATE dbo.FactWeeklySales
        SET weekly_units_sold = 0;
    """

    with patch.object(
        executor,
        "_get_connection"
    ) as mock_connection:

        try:
            executor.execute_query(query)

            raise AssertionError(
                "UPDATE query was not blocked."
            )

        except SQLExecutionError as error:
            print("PASS: UPDATE blocked:", error)

        mock_connection.assert_not_called()


def test_insert_is_blocked_before_connection():

    executor = SQLExecutor()

    query = """
        INSERT INTO dbo.DimProduct
        (item_id)
        VALUES ('TEST');
    """

    with patch.object(
        executor,
        "_get_connection"
    ) as mock_connection:

        try:
            executor.execute_query(query)

            raise AssertionError(
                "INSERT query was not blocked."
            )

        except SQLExecutionError as error:
            print("PASS: INSERT blocked:", error)

        mock_connection.assert_not_called()


def test_drop_is_blocked_before_connection():

    executor = SQLExecutor()

    query = """
        DROP TABLE dbo.DimProduct;
    """

    with patch.object(
        executor,
        "_get_connection"
    ) as mock_connection:

        try:
            executor.execute_query(query)

            raise AssertionError(
                "DROP query was not blocked."
            )

        except SQLExecutionError as error:
            print("PASS: DROP blocked:", error)

        mock_connection.assert_not_called()


if __name__ == "__main__":

    print("=" * 60)
    print("RETAILMIND SQL EXECUTOR SECURITY TESTS")
    print("=" * 60)

    test_valid_query_reaches_database()
    test_delete_is_blocked_before_connection()
    test_update_is_blocked_before_connection()
    test_insert_is_blocked_before_connection()
    test_drop_is_blocked_before_connection()

    print("\nAll security tests passed.")
