from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from agent.state import SQLAgentState


class SQLAgentGraph:

    def __init__(self, nodes, edges, approval):

        self.nodes = nodes
        self.edges = edges
        self.approval = approval

    def build_graph(self):

        workflow = StateGraph(SQLAgentState)

        workflow.add_node("generate_sql",self.nodes.generate_sql)

        workflow.add_node("validate_sql",self.nodes.validate_sql)

        workflow.add_node("execute_sql",self.nodes.execute_sql)

        workflow.add_node("human_approval",self.approval.request_approval)

        workflow.add_edge(START, "generate_sql")

        workflow.add_edge("generate_sql","validate_sql")

        workflow.add_conditional_edges("validate_sql",self.edges.route_by_sql_validation,
            {
                "execute": "execute_sql",
                "approval": "human_approval",
                "end": END
            }
        )

        workflow.add_conditional_edges("human_approval",self.edges.route_after_approval,
            {
                "execute": "execute_sql",
                "end": END
            }
        )

        workflow.add_edge("execute_sql", END)

        return workflow.compile(
            checkpointer=MemorySaver()
        )