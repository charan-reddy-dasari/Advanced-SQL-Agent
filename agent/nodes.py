
import json

from agent.state import SQLAgentState

from guardrails.validator import SQLValidator
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

from config.settings import LLM_CONFIG


class SQLAgentNodes:

    def __init__(
        self,
        sql_validator,
        sql_executor,
        llm=None
    ):

        self.sql_validator = sql_validator
        self.sql_executor = sql_executor

        # Initialize LLM only once
        self.llm = llm or ChatGroq(
            model=LLM_CONFIG["model"],
            temperature=LLM_CONFIG["temperature"],
            api_key=LLM_CONFIG["api_key"]
        )

        self.prompt = ChatPromptTemplate.from_messages([
            (
                "system",
                """
                You are an expert PostgreSQL query generator.

                Generate SQL queries based on the user request
                and the provided database schema.

                Rules:
                1. Generate valid PostgreSQL SQL.
                2. Use only tables and columns from the schema.
                3. Never invent table or column names.
                4. Generate only one SQL statement.
                5. Never execute the query.
                6. Return only SQL without markdown.
                """
            ),
            (
                "human",
                """
                Database Schema:
                {schema}

                User Request:
                {user_query}
                """
            )
        ])

        self.sql_chain = self.prompt | self.llm

    # -----------------------------------------
    # SQL GENERATION NODE
    # -----------------------------------------


    def generate_sql(self, state: SQLAgentState):

        print("\n========== SQL GENERATION ==========")

        try:

            print("User Query:", state.get("user_query"))
            print("Schema Available:", bool(state.get("schema")))

            response = self.sql_chain.invoke({
                "schema": json.dumps(
                    state["schema"],
                    indent=2,
                    default=str
                ),
                "user_query": state["user_query"]
            })

            print("Raw LLM Response:", repr(response.content))

            sql_query = response.content.strip()

            # Remove markdown code fences if generated
            if sql_query.startswith("```"):
                sql_query = sql_query.replace("```sql", "")
                sql_query = sql_query.replace("```postgresql", "")
                sql_query = sql_query.replace("```", "")
                sql_query = sql_query.strip()

            if not sql_query:
                raise ValueError("LLM returned empty SQL")

            print("Generated SQL:", sql_query)
            print("====================================")


            state['generated_sql']  = sql_query

            return {
                "generated_sql": sql_query
            }

        except Exception as e:

            print("\nSQL GENERATION FAILED!")
            print("Error:", repr(e))

            raise RuntimeError(
                f"SQL generation failed: {e}"
            ) from e


    # -----------------------------------------
    # SQL VALIDATION NODE
    # -----------------------------------------

    def validate_sql(self, state: SQLAgentState):

        sql_query = state.get("generated_sql", "")

        if not sql_query or not sql_query.strip():


            state["validation_status"] = "REJECT"
            state["operation"] = None
            state["validation_message"] = "Empty SQL query is not allowed"

            return {
                "validation_status": "REJECT",
                "operation": None,
                "validation_message": "Empty SQL query is not allowed"
            }

        validation_result = self.sql_validator.validate_query(
            query=sql_query,
            schema=state["schema"],
            user_query=state.get("user_query")
        )

        state["validation_status"] = validation_result["status"]
        state["operation"] = validation_result.get("operation")
        state["validation_message"] = validation_result.get("message")

        return {
            "validation_status": validation_result["status"],
            "operation": validation_result.get("operation"),
            "validation_message": validation_result.get("message")
        }

    # -----------------------------------------
    # SQL EXECUTION NODE
    # -----------------------------------------

    def execute_sql(self, state: SQLAgentState):

        sql_query = state['generated_sql']

        try:

            result = self.sql_executor.execute_query(sql_query)

            if result["success"]:

                state["execution_result"] = result
                state['execution_error'] = None
                state['execution_status'] = "SUCCESS"
                return {
                    "execution_status": "SUCCESS",
                    "execution_result": result,
                    "execution_error": None
                }

            else:
                state["execution_result"] = None
                state['execution_error'] = result.get("error")
                state['execution_status'] = "FAILED"
                return {
                    "execution_status": "FAILED",
                    "execution_result": None,
                    "execution_error": result.get("error")
                }

        except Exception as e:

            state["execution_result"] = None
            state['execution_error'] = str(e)
            state['execution_status'] = "FAILED"

            return {
                "execution_status": "FAILED",
                "execution_result": None,
                "execution_error": str(e)
            }

