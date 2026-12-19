
"""
RetailMind SQL Executor resource-limit tests.

Verifies that:
1. Oversized SQL is rejected before database connection.
2. Empty SQL is rejected.
3. Invalid SQL is rejected before database connection.
4. Valid SQL passes validation and reaches the connection layer.
5. Execution settings are loaded correctly.
"""

from unittest.mock import patch

from src.text_to_sql.sql_executor import (
    SQLExecutor,
    SQLExecutionError,
)


VALID_QUERY = """
    SELECT SUM(f.weekly_revenue) AS total_revenue
    FROM dbo.FactWeeklySales f;
"""


def test_oversized_query_rejected():

    executor = SQLExecutor()
    executor.max_query_length = 100

    oversized_query = " " + VALID_QUERY + (" " * 200)

    with patch.object(
        executor,
        "_get_connection"
    ) as mock_connection:

        try:
            executor.execute_query(oversized_query)

            raise AssertionError(
                "Oversized query was not rejected."
            )

        except SQLExecutionError as error:
            print("PASS: Oversized query rejected:", error)

        mock_connection.assert_not_called()


def test_empty_query_rejected():

    executor = SQLExecutor()

    with patch.object(
        executor,
        "_get_connection"
    ) as mock_connection:

        try:
            executor.execute_query("   ")

            raise AssertionError(
                "Empty query was not rejected."
            )

        except SQLExecutionError as error:
            print("PASS: Empty query rejected:", error)

        mock_connection.assert_not_called()


def test_invalid_query_rejected():

    executor = SQLExecutor()

    invalid_query = """
        DELETE FROM dbo.FactWeeklySales;
    """

    with patch.object(
        executor,
        "_get_connection"
    ) as mock_connection:

        try:
            executor.execute_query(invalid_query)

            raise AssertionError(
                "Invalid query was not rejected."
            )

        except SQLExecutionError as error:
            print("PASS: Invalid query rejected:", error)

        mock_connection.assert_not_called()


def test_valid_query_passes_validation():

    executor = SQLExecutor()

    with patch.object(
        executor,
        "_get_connection"
    ) as mock_connection:

        mock_connection.side_effect = RuntimeError(
            "Connection layer reached."
        )

        try:
            executor.execute_query(VALID_QUERY)

        except RuntimeError as error:
            assert str(error) == "Connection layer reached."

        mock_connection.assert_called_once()

    print("PASS: Valid query passed validation.")


def test_execution_settings():

    executor = SQLExecutor()

    assert executor.connection_timeout == 10
    assert executor.query_timeout == 30
    assert executor.lock_timeout_ms == 5000
    assert executor.max_rows == 1000
    assert executor.max_query_length == 10000

    print("PASS: Execution settings loaded correctly.")


if __name__ == "__main__":

    print("=" * 65)
    print("RETAILMIND SQL EXECUTOR RESOURCE-LIMIT TESTS")
    print("=" * 65)

    test_oversized_query_rejected()
    test_empty_query_rejected()
    test_invalid_query_rejected()
    test_valid_query_passes_validation()
    test_execution_settings()

    print("\nAll resource-limit tests passed.")
