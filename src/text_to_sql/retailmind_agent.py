
"""
RetailMind Text-to-SQL Agent.

Pipeline:
Natural language -> Gemini -> SQL validation -> SQL execution -> DataFrame
"""

from dataclasses import dataclass
from typing import Optional

import pandas as pd

from src.text_to_sql.sql_generator import SQLGenerator
from src.text_to_sql.sql_validator import (
    SQLValidator,
    SQLValidationError
)
from src.text_to_sql.sql_executor import (
    SQLExecutor,
    SQLExecutionError
)


@dataclass
class AgentResponse:
    question: str
    status: str
    generated_sql: Optional[str] = None
    result: Optional[pd.DataFrame] = None
    message: Optional[str] = None


class RetailMindAgent:

    def __init__(self):

        self.generator = SQLGenerator()
        self.validator = SQLValidator()
        self.executor = SQLExecutor()

    def ask(self, question: str) -> AgentResponse:

        if not question or not question.strip():
            return AgentResponse(
                question=question,
                status="error",
                message="Please enter a business question."
            )

        generated_sql = None

        try:
            # 1. Generate SQL using Gemini
            generated_sql = self.generator.generate_sql(question)

            # 2. Handle unsupported questions
            if generated_sql.strip().upper().startswith("UNSUPPORTED:"):
                return AgentResponse(
                    question=question,
                    status="unsupported",
                    generated_sql=generated_sql,
                    message=generated_sql
                )

            # 3. Validate generated SQL
            self.validator.validate(generated_sql)

            # 4. Execute only after successful validation
            result = self.executor.execute_query(generated_sql)

            return AgentResponse(
                question=question,
                status="success",
                generated_sql=generated_sql,
                result=result,
                message="Query executed successfully."
            )

        except SQLValidationError as error:

            return AgentResponse(
                question=question,
                status="validation_error",
                generated_sql=generated_sql,
                message=str(error)
            )

        except SQLExecutionError as error:

            return AgentResponse(
                question=question,
                status="execution_error",
                generated_sql=generated_sql,
                message=str(error)
            )

        except Exception as error:

            return AgentResponse(
                question=question,
                status="error",
                generated_sql=generated_sql,
                message=f"{type(error).__name__}: {error}"
            )

    def close(self):
        self.generator.gemini.close()


if __name__ == "__main__":

    agent = RetailMindAgent()

    try:

        question = (
            "Show total revenue by product category, "
            "ordered from highest to lowest revenue."
        )

        print("=" * 65)
        print("RETAILMIND TEXT-TO-SQL ANALYTICS AGENT")
        print("=" * 65)

        print("\nBusiness Question:")
        print(question)

        response = agent.ask(question)

        print("\nAgent Status:")
        print(response.status)

        if response.generated_sql:
            print("\nGenerated SQL:")
            print(response.generated_sql)

        if response.status == "success":

            print("\nQuery Results:")
            print(response.result.to_string(index=False))

            print("\nResult Shape:")
            print(response.result.shape)

        else:
            print("\nMessage:")
            print(response.message)

    finally:
        agent.close()
