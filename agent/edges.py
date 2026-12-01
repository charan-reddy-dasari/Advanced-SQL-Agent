
from agent import state
from agent.state import SQLAgentState

class ConditionalRoutes:

    def route_by_sql_validation(self, state: SQLAgentState) -> str:

        status = state.get("validation_status")

        if status == "ALLOW":
            return "execute"

        elif status == "APPROVAL_REQUIRED":
            return "approval"

        elif status in {"REJECT", "ERROR"}:
            return "end"

        return "end"

    def route_after_approval(self, state: SQLAgentState):

        approval_status = str(state.get("approval_status", "")).strip().upper()
        print("Approval Status:", approval_status)

        if approval_status == "APPROVE":
            return "execute"

        return "end"
