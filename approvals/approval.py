from langgraph.types import interrupt


class HumanApproval:

    def request_approval(self, state):

        decision = interrupt({
            "message": "Database operation requires approval",
            "operation": state["operation"],
            "generated_sql": state["generated_sql"],
            "options": ["APPROVE", "REJECT"]
        })

        decision = str(decision).strip().upper()
        if decision not in {"APPROVE", "REJECT"}:
            decision = "REJECT"

        return {
            "approval_status": decision,
            "approval_message": (
                "Database operation approved"
                if decision == "APPROVE"
                else "Database operation rejected"
            )
        }