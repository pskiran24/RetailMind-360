
"""
RetailMind SQL Executor.

Executes validated, read-only SQL queries against RetailMindDB.

Safeguards:
1. SQL validation before database connection.
2. Connection timeout.
3. Query execution timeout.
4. SQL Server lock timeout.
5. Maximum query length.
6. Maximum returned rows.
7. Reliable cursor and connection cleanup.
"""

import os
from pathlib import Path

import pandas as pd
import pyodbc
from dotenv import load_dotenv

from src.text_to_sql.sql_validator import (
    SQLValidator,
    SQLValidationError,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


class SQLExecutionError(Exception):
    """Raised when database execution fails."""
    pass


class SQLExecutor:

    def __init__(self):

        self.server = os.getenv("DB_SERVER")
        self.database = os.getenv("DB_NAME", "RetailMindDB")
        self.username = os.getenv("DB_USERNAME")
        self.password = os.getenv("DB_PASSWORD")

        self.driver = os.getenv(
            "DB_DRIVER",
            "ODBC Driver 18 for SQL Server"
        )

        self.encrypt = os.getenv("DB_ENCRYPT", "no")

        self.trust_certificate = os.getenv(
            "DB_TRUST_SERVER_CERTIFICATE",
            "yes"
        )

        # Execution safeguards.
        self.connection_timeout = self._get_positive_int(
            "DB_CONNECTION_TIMEOUT", 10
        )

        self.query_timeout = self._get_positive_int(
            "DB_QUERY_TIMEOUT", 30
        )

        self.lock_timeout_ms = self._get_positive_int(
            "DB_LOCK_TIMEOUT_MS", 5000
        )

        self.max_rows = self._get_positive_int(
            "DB_MAX_ROWS", 1000
        )

        self.max_query_length = self._get_positive_int(
            "DB_MAX_QUERY_LENGTH", 10000
        )

        self.validator = SQLValidator()

        required = {
            "DB_SERVER": self.server,
            "DB_USERNAME": self.username,
            "DB_PASSWORD": self.password,
        }

        missing = [
            key for key, value in required.items()
            if not value
        ]

        if missing:
            raise ValueError(
                f"Missing database settings: {', '.join(missing)}"
            )

    @staticmethod
    def _get_positive_int(name: str, default: int) -> int:
        """Read and validate a positive integer setting."""

        value = os.getenv(name, str(default))

        try:
            parsed = int(value)

        except (TypeError, ValueError) as error:
            raise ValueError(
                f"{name} must be a positive integer."
            ) from error

        if parsed <= 0:
            raise ValueError(
                f"{name} must be greater than zero."
            )

        return parsed

    def _validate_query(self, sql: str):
        """Validate SQL before opening a database connection."""

        if not isinstance(sql, str) or not sql.strip():
            raise SQLExecutionError("SQL query is empty.")

        if len(sql) > self.max_query_length:
            raise SQLExecutionError(
                "SQL query exceeds the maximum allowed length "
                f"of {self.max_query_length} characters."
            )

        try:
            self.validator.validate(sql)

        except SQLValidationError as error:
            raise SQLExecutionError(
                f"SQL validation rejected the query: {error}"
            ) from error

    def _get_connection(self):
        """Create a database connection with a connection timeout."""

        connection_string = (
            f"DRIVER={{{self.driver}}};"
            f"SERVER={self.server};"
            f"DATABASE={self.database};"
            f"UID={self.username};"
            f"PWD={self.password};"
            f"Encrypt={self.encrypt};"
            f"TrustServerCertificate={self.trust_certificate};"
        )

        try:

            connection = pyodbc.connect(
                connection_string,
                timeout=self.connection_timeout,
                autocommit=True
            )

            # Query execution timeout in seconds.
            connection.timeout = self.query_timeout

            return connection

        except pyodbc.Error as error:
            raise SQLExecutionError(
                f"Database connection failed: {error}"
            ) from error

    def execute_query(self, sql: str) -> pd.DataFrame:
        """
        Validate and execute a SQL query.

        Validation occurs before database connection.
        """

        self._validate_query(sql)

        connection = self._get_connection()
        cursor = None

        try:

            cursor = connection.cursor()

            # Set session-level execution safeguards.
            cursor.execute(
                "SET TRANSACTION ISOLATION LEVEL READ COMMITTED;"
            )

            cursor.execute(
                f"SET LOCK_TIMEOUT {self.lock_timeout_ms};"
            )

            # Execute the validated business query.
            cursor.execute(sql)

            if cursor.description is None:
                raise SQLExecutionError(
                    "Query did not return a result set."
                )

            columns = [
                column[0] for column in cursor.description
            ]

            # Fetch at most max_rows + 1 to detect truncation.
            rows = cursor.fetchmany(self.max_rows + 1)

            truncated = len(rows) > self.max_rows
            rows = rows[:self.max_rows]

            dataframe = pd.DataFrame(
                [tuple(row) for row in rows],
                columns=columns
            )

            dataframe.attrs["truncated"] = truncated
            dataframe.attrs["max_rows"] = self.max_rows

            return dataframe

        except SQLExecutionError:
            raise

        except pyodbc.Error as error:
            raise SQLExecutionError(
                f"SQL execution failed: {error}"
            ) from error

        except (ValueError, TypeError) as error:
            raise SQLExecutionError(
                f"Result conversion failed: {error}"
            ) from error

        finally:

            if cursor is not None:
                try:
                    cursor.close()
                except pyodbc.Error:
                    pass

            try:
                connection.close()
            except pyodbc.Error:
                pass


if __name__ == "__main__":

    executor = SQLExecutor()

    test_query = """
        SELECT
            p.cat_id AS product_category,
            SUM(f.weekly_revenue) AS total_revenue
        FROM dbo.FactWeeklySales f
        INNER JOIN dbo.DimProduct p
            ON f.ProductKey = p.ProductKey
        GROUP BY p.cat_id
        ORDER BY total_revenue DESC;
    """

    try:

        print("Connecting to RetailMindDB...")

        print("\nExecution configuration:")
        print("Connection timeout:", executor.connection_timeout)
        print("Query timeout:", executor.query_timeout)
        print("Lock timeout (ms):", executor.lock_timeout_ms)
        print("Maximum returned rows:", executor.max_rows)
        print("Maximum query length:", executor.max_query_length)

        result = executor.execute_query(test_query)

        print("\nQuery executed successfully.")
        print("\nResults:")
        print(result.to_string(index=False))

        print("\nDataFrame shape:", result.shape)
        print("Columns:", result.columns.tolist())
        print("Truncated:", result.attrs["truncated"])

    except SQLExecutionError as error:

        print("\nExecution blocked or failed:")
        print(error)
