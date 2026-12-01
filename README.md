# Advanced SQL Agent

An interactive natural-language interface for querying a PostgreSQL database.
The agent generates SQL, validates it against the database schema, and requires
human approval before executing data-changing statements.

## Run the Streamlit UI

Configure the database and LLM environment variables in `.env`, then install
the project dependencies and start Streamlit:

```powershell
uv sync
uv run streamlit run streamlit_app.py
```

Read-only queries execute after validation. For `INSERT`, `UPDATE`, and
`DELETE` statements, review the generated SQL and choose **Approve and execute**
or **Reject** in the UI.