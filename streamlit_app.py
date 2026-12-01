import streamlit as st

from main import AdvancedSQLAgent


@st.cache_resource
def get_agent():
    return AdvancedSQLAgent()


st.set_page_config(page_title="Advanced SQL Agent", page_icon=":database:")
st.title("Advanced SQL Agent")
st.caption("Ask questions about your PostgreSQL database in plain language.")

try:
    agent = get_agent()
except Exception as error:
    st.error(f"Could not initialize the SQL agent: {error}")
    st.stop()

with st.form("query_form"):
    user_query = st.text_area(
        "What would you like to query?",
        placeholder="For example: Show the five newest orders",
    )
    user = st.text_input("User", value="admin")
    submitted = st.form_submit_button("Generate SQL")

if submitted:
    if not user_query.strip():
        st.warning("Enter a request before submitting.")
    else:
        try:
            with st.spinner("Generating and validating SQL..."):
                response, thread_id = agent.start_query(user_query, user)
            st.session_state["agent_response"] = response
            st.session_state["agent_thread_id"] = thread_id
        except Exception as error:
            st.error(f"Could not process the request: {error}")

response = st.session_state.get("agent_response")
thread_id = st.session_state.get("agent_thread_id")

if response:
    st.subheader("Generated SQL")
    st.code(response.get("generated_sql") or "No SQL was generated.", language="sql")

    details = st.columns(3)
    details[0].metric("Validation", response.get("validation_status") or "—")
    details[1].metric("Operation", response.get("operation") or "—")
    details[2].metric("Execution", response.get("execution_status") or "—")

    if response.get("validation_message"):
        st.info(response["validation_message"])

    interruptions = response.get("__interrupt__")
    if interruptions:
        approval = interruptions[0].value
        st.warning(approval.get("message", "Approval is required to continue."))
        st.write(f"Operation: **{approval.get('operation', 'Unknown')}**")

        approve_column, reject_column = st.columns(2)
        if approve_column.button("Approve and execute", type="primary"):
            try:
                with st.spinner("Executing approved SQL..."):
                    response = agent.resume_query("APPROVE", thread_id)
                st.session_state["agent_response"] = response
                st.rerun()
            except Exception as error:
                st.error(f"Could not resume the agent: {error}")

        if reject_column.button("Reject"):
            try:
                response = agent.resume_query("REJECT", thread_id)
                st.session_state["agent_response"] = response
                st.rerun()
            except Exception as error:
                st.error(f"Could not resume the agent: {error}")

    execution_result = response.get("execution_result")
    if execution_result:
        if execution_result.get("data") is not None:
            st.subheader("Query Results")
            st.dataframe(execution_result["data"], use_container_width=True)
            st.caption(f"Rows returned: {execution_result.get('row_count', 0)}")
        elif execution_result.get("message"):
            st.success(execution_result["message"])
            st.caption(f"Rows affected: {execution_result.get('rows_affected', 0)}")

    if response.get("execution_error"):
        st.error(f"Query execution failed: {response['execution_error']}")
