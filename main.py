
import os
from uuid import uuid4

from sqlalchemy.engine import URL
from langgraph.types import Command

# Configuration
from config.settings import DB_CONFIG, LLM_CONFIG

# Database
from database.connection import DatabaseConnection
from database.schema import SchemaInspector
from database.executor import SQLExecutor

# Guardrails
from guardrails.validator import SQLValidator

# Agent
from agent.nodes import SQLAgentNodes
from agent.edges import ConditionalRoutes
from agent.graph import SQLAgentGraph

# Human approval
from approvals.approval import HumanApproval


class AdvancedSQLAgent:

    def __init__(self):

        # 1. Initialize database connection
        database_url = URL.create(
            drivername="postgresql+psycopg",
            username=DB_CONFIG["username"],
            password=DB_CONFIG["password"],
            host=DB_CONFIG["host"],
            port=int(DB_CONFIG["port"]),
            database=DB_CONFIG["database"]
        )

        self.db = DatabaseConnection(
            database_url.render_as_string(
                hide_password=False
            )
        )

        self.engine = self.db.get_engine()

        # 2. Initialize schema inspector
        self.schema_inspector = SchemaInspector(
            engine=self.engine,
            schema="public"
        )

        # 3. Initialize SQL validator
        self.sql_validator = SQLValidator(
            dialect="postgres",
            schema_name="public"
        )

        # 4. Initialize SQL executor
        self.sql_executor = SQLExecutor(
            engine=self.engine
        )

        # 5. Initialize agent nodes
        self.nodes = SQLAgentNodes(
            sql_validator=self.sql_validator,
            sql_executor=self.sql_executor
        )

        # 6. Initialize conditional routes
        self.edges = ConditionalRoutes()

        # 7. Initialize human approval
        self.approval = HumanApproval()

        # 8. Build LangGraph
        self.agent_graph = SQLAgentGraph(
            nodes=self.nodes,
            edges=self.edges,
            approval=self.approval
        )

        self.app = self.agent_graph.build_graph()

    def start_query(self, user_query: str, user: str = "admin"):
        schema = self.schema_inspector.get_database_schema()
        initial_state = {
            "user_query": user_query,
            "user": user,
            "schema": schema,
            "sql_query": "",
            "generated_sql": "",
            "operation": "",
            "validation_status": "",
            "validation_message": "",
            "approval_status": None,
            "approval_message": None,
            "execution_status": None,
            "execution_result": None,
            "execution_error": None,
            "final_response": None,
        }
        thread_id = str(uuid4())
        config = {"configurable": {"thread_id": thread_id}}
        return self.app.invoke(initial_state, config=config), thread_id

    def resume_query(self, decision: str, thread_id: str):
        normalized_decision = decision.strip().upper()
        if normalized_decision not in {"APPROVE", "REJECT"}:
            raise ValueError("Decision must be APPROVE or REJECT")

        config = {"configurable": {"thread_id": thread_id}}
        return self.app.invoke(
            Command(resume=normalized_decision),
            config=config,
        )

    # -----------------------------------------
    # RUN AGENT
    # -----------------------------------------

    def run(self, user_query: str, user: str = "admin"):
        try:
            # Start LangGraph execution
            response, thread_id = self.start_query(user_query, user)

            # Human-in-the-loop handling
            while response.get("__interrupt__"):

                interrupt_data = response["__interrupt__"][0].value

                print("\n HUMAN APPROVAL REQUIRED")
                print("--------------------------------")
                print("Operation:", interrupt_data["operation"])
                print("SQL Query:", interrupt_data["generated_sql"])
                print("--------------------------------")

                decision = input(
                    "Enter APPROVE or REJECT: "
                ).strip().upper()

                while decision not in {"APPROVE", "REJECT"}:
                    decision = input(
                        "Invalid choice. Enter APPROVE or REJECT: "
                    ).strip().upper()

                response = self.resume_query(decision, thread_id)

            # Final result
            print("\n AGENT EXECUTION RESULT")
            print("--------------------------------")

            print(
                "Generated SQL:",
                response.get("generated_sql")
            )

            print(
                "Validation:",
                response.get("validation_status")
            )

            print(
                "Operation:",
                response.get("operation")
            )

            print(
                "Approval:",
                response.get("approval_status")
            )

            print(
                "Execution Status:",
                response.get("execution_status")
            )

            if response.get("execution_result"):
                print(
                    "Execution Result:",
                    response["execution_result"]
                )

            if response.get("execution_error"):
                print(
                    "Execution Error:",
                    response["execution_error"]
                )

            if response.get("validation_message"):
                print(
                    "Validation Message:",
                    response["validation_message"]
                )

            return response

        except Exception as e:

            print("Agent Error:", str(e))
            raise

    # -----------------------------------------
    # CLEANUP
    # -----------------------------------------

    def close(self):
        self.db.close()


# ---------------------------------------------
# APPLICATION ENTRY POINT
# ---------------------------------------------

def main():

    agent = AdvancedSQLAgent()

    try:

        print("Advanced SQL Agent Started")
        print("Type 'exit' to stop")

        while True:

            user_query = input(
                "\nEnter your database request: "
            ).strip()

            if user_query.lower() in {"exit", "quit"}:
                break

            if not user_query:
                continue

            agent.run(
                user_query=user_query,
                user="admin"
            )

    finally:
        agent.close()


if __name__ == "__main__":
    main()
