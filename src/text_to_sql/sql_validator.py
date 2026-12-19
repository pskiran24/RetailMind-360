
"""
RetailMind SQL Validator.

Restricted SELECT-only T-SQL validator.

Security checks:
1. Exactly one SELECT statement.
2. Exactly one SELECT scope.
3. Approved RetailMind tables and columns only.
4. Approved aggregate functions only.
5. No DML, DDL or transaction operations.
6. No comments, variables or temporary objects.
7. No cross-database or non-dbo schema access.
8. No unsupported SQL Server-specific clauses or hints.
"""

import re

import sqlglot
from sqlglot import exp

from src.text_to_sql.schema_context import TABLES


class SQLValidationError(Exception):
    """Raised when a SQL query violates validation rules."""
    pass


class SQLValidator:

    DIALECT = "tsql"

    ALLOWED_TABLES = {
        name.lower() for name in TABLES
    }

    ALLOWED_COLUMNS = {
        table.lower(): {
            column.lower()
            for column in details["columns"]
        }
        for table, details in TABLES.items()
    }

    ALLOWED_FUNCTIONS = {
        "SUM",
        "COUNT",
        "AVG",
        "MIN",
        "MAX",
    }

    BLOCKED_EXPRESSIONS = (
        exp.Insert,
        exp.Update,
        exp.Delete,
        exp.Drop,
        exp.Alter,
        exp.Create,
        exp.Command,
        exp.Merge,
        exp.Transaction,
        exp.Commit,
        exp.Rollback,
        exp.Into,
        exp.Union,
        exp.Intersect,
        exp.Except,
        exp.CTE,
        exp.Subquery,
        exp.Window,
    )

    def _check_raw_sql(self, sql: str):
        """
        Reject unsupported or potentially unsafe SQL syntax.

        These checks are deliberately conservative.
        A matching keyword inside a string literal may also
        cause rejection.
        """

        if "--" in sql or "/*" in sql or "*/" in sql:
            raise SQLValidationError(
                "SQL comments are not allowed."
            )

        if "@" in sql:
            raise SQLValidationError(
                "SQL variables and parameters are not allowed."
            )

        if "#" in sql:
            raise SQLValidationError(
                "Temporary-table references are not allowed."
            )

        if "```" in sql:
            raise SQLValidationError(
                "Markdown code fences are not allowed."
            )

        # Reject SQL Server XML and JSON output clauses.
        if re.search(
            r"\bFOR\s+(XML|JSON)\b",
            sql,
            flags=re.IGNORECASE
        ):
            raise SQLValidationError(
                "FOR XML and FOR JSON clauses are not allowed."
            )

        # Reject SQL Server table hints, including NOLOCK.
        if re.search(
            r"\bWITH\s*\(",
            sql,
            flags=re.IGNORECASE
        ):
            raise SQLValidationError(
                "SQL Server table hints are not allowed."
            )

        # Reject TABLESAMPLE.
        if re.search(
            r"\bTABLESAMPLE\b",
            sql,
            flags=re.IGNORECASE
        ):
            raise SQLValidationError(
                "TABLESAMPLE is not allowed."
            )

        # Reject query-level optimizer hints.
        if re.search(
            r"\bOPTION\s*\(",
            sql,
            flags=re.IGNORECASE
        ):
            raise SQLValidationError(
                "SQL query hints are not allowed."
            )

        # Reject FOR BROWSE.
        if re.search(
            r"\bFOR\s+BROWSE\b",
            sql,
            flags=re.IGNORECASE
        ):
            raise SQLValidationError(
                "FOR BROWSE is not allowed."
            )

    def validate(self, sql: str) -> bool:

        if not isinstance(sql, str) or not sql.strip():
            raise SQLValidationError("SQL query is empty.")

        if sql.strip().upper().startswith("UNSUPPORTED:"):
            raise SQLValidationError(
                "Question is unsupported by the database schema."
            )

        self._check_raw_sql(sql)

        try:
            statements = sqlglot.parse(
                sql,
                read=self.DIALECT
            )

        except sqlglot.errors.ParseError as error:
            raise SQLValidationError(
                f"SQL parsing failed: {error}"
            ) from error

        if len(statements) != 1 or statements[0] is None:
            raise SQLValidationError(
                "Only one SQL statement is allowed."
            )

        tree = statements[0]

        if not isinstance(tree, exp.Select):
            raise SQLValidationError(
                "Only SELECT statements are allowed."
            )

        # Enforce a single SELECT scope.
        select_nodes = list(tree.find_all(exp.Select))

        if len(select_nodes) != 1:
            raise SQLValidationError(
                "Nested SELECT statements are not allowed."
            )

        # Reject unsupported AST constructs.
        for node in tree.walk():

            if isinstance(node, self.BLOCKED_EXPRESSIONS):
                raise SQLValidationError(
                    f"Unsupported SQL construct: "
                    f"{type(node).__name__}"
                )

            if isinstance(node, exp.Func):

                function_name = node.sql_name().upper()

                if function_name not in self.ALLOWED_FUNCTIONS:
                    raise SQLValidationError(
                        f"SQL function is not allowed: "
                        f"{function_name}"
                    )

        # Validate table references and aliases.
        alias_mapping = {}
        table_nodes = list(tree.find_all(exp.Table))

        if not table_nodes:
            raise SQLValidationError(
                "Query must reference an approved RetailMind table."
            )

        for table in table_nodes:

            table_name = table.name.lower()
            schema_name = table.db

            if table_name not in self.ALLOWED_TABLES:
                raise SQLValidationError(
                    f"Table is not allowed: {table.name}"
                )

            if schema_name and schema_name.lower() != "dbo":
                raise SQLValidationError(
                    f"Schema is not allowed: {schema_name}"
                )

            if table.catalog:
                raise SQLValidationError(
                    "Cross-database references are not allowed."
                )

            alias = table.alias_or_name.lower()

            if alias in alias_mapping:
                raise SQLValidationError(
                    f"Duplicate table alias: {alias}"
                )

            alias_mapping[alias] = table_name

        # Collect output aliases.
        output_aliases = {
            projection.alias.lower()
            for projection in tree.expressions
            if isinstance(projection, exp.Alias)
        }

        # Validate column references.
        for column in tree.find_all(exp.Column):

            if column.is_star:
                raise SQLValidationError(
                    "Wildcard columns are not allowed."
                )

            column_name = column.name.lower()
            alias = column.table.lower()

            # Permit output aliases in ORDER BY only.
            if (
                not alias
                and column_name in output_aliases
                and isinstance(column.parent, exp.Ordered)
            ):
                continue

            if not alias:
                raise SQLValidationError(
                    f"Unqualified column is not allowed: "
                    f"{column.name}"
                )

            if alias not in alias_mapping:
                raise SQLValidationError(
                    f"Unknown table alias: {column.table}"
                )

            actual_table = alias_mapping[alias]

            if column_name not in self.ALLOWED_COLUMNS[actual_table]:
                raise SQLValidationError(
                    f"Column is not allowed: "
                    f"{actual_table}.{column.name}"
                )

        return True


if __name__ == "__main__":

    validator = SQLValidator()

    test_queries = {

        "Valid category revenue query": """
            SELECT
                p.cat_id AS product_category,
                SUM(f.weekly_revenue) AS total_revenue
            FROM dbo.FactWeeklySales f
            INNER JOIN dbo.DimProduct p
                ON f.ProductKey = p.ProductKey
            GROUP BY p.cat_id
            ORDER BY total_revenue DESC
        """,

        "Invalid table": """
            SELECT c.customer_id
            FROM dbo.Customer c
        """,

        "Invalid column": """
            SELECT f.unknown_column
            FROM dbo.FactWeeklySales f
        """,

        "Invalid operation": """
            DELETE FROM dbo.FactWeeklySales
        """,

        "Unapproved function": """
            SELECT GETDATE() AS current_date
            FROM dbo.DimWeek w
        """
    }

    for test_name, query in test_queries.items():

        print(f"\nTest: {test_name}")

        try:
            result = validator.validate(query)
            print("PASS:", result)

        except SQLValidationError as error:
            print("BLOCKED:", error)
