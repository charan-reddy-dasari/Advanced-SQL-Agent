from typing import Optional, TypedDict, Any

class SQLAgentState(TypedDict):
    user_query: str

    generated_sql:str

    validation_status:str

    operation:str

    validation_message : str

    schema: Any


    approval_status: Optional[str]
    approval_message: Optional[str]

    # SQL execution
    execution_result: Any
    execution_error: Optional[str]
    execution_status: Optional[str]

    # Final response
    final_response: Optional[str]