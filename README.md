# Advanced SQL Agent

Advanced SQL Agent is a Python application that turns plain-language requests
into PostgreSQL queries. It reads the database schema, asks a language model to
generate SQL, validates the generated statement, and runs it through SQLAlchemy.
Use the included Streamlit interface for interactive requests and approvals, or
run the command-line interface from a terminal.

## How it works

For each request, the agent:

1. Reads tables, columns, primary keys, and foreign keys from the PostgreSQL
   `public` schema.
2. Sends the schema and user request to a Groq chat model to generate one SQL
   statement.
3. Parses the statement with SQLGlot and checks that it is one of the supported
   operations (`SELECT`, `INSERT`, `UPDATE`, or `DELETE`) and refers only to
   known tables in the configured schema.
4. Executes valid `SELECT` statements automatically. For `INSERT`, `UPDATE`,
   and `DELETE`, pauses for an explicit human decision.
5. Executes an approved statement and displays its results or any execution
   error.

The workflow is implemented as a LangGraph graph. Its approval interrupt is
resumed with the same graph thread after the user approves or rejects the
statement.

## Requirements

- Python 3.12 or later
- PostgreSQL database
- Groq API key and a model available to the configured Groq account
- [uv](https://docs.astral.sh/uv/) for dependency management

## Configuration

Create a `.env` file in the project root and set the database connection and
LLM settings:

```dotenv
DB_NAME=your_database
DB_USER=your_database_user
DB_PASSWORD=your_database_password
DB_HOST=localhost
DB_PORT=5432

LLM_API_KEY=your_groq_api_key
LLM_MODEL_NAME=qwen/qwen3.8-27b
LLM_TEMPERATURE=0.7
```

`LLM_MODEL_NAME` and `LLM_TEMPERATURE` are optional; the values above are the
current defaults. Keep `.env` private and do not commit credentials.

The agent introspects the `public` schema. Ensure the configured database user
has permission to inspect that schema and perform only the database operations
you intend to allow.

## Install

From the project root:

```powershell
uv sync
```

## Run the Streamlit UI

```powershell
uv run streamlit run streamlit_app.py
```

Enter a request in the page and select **Generate SQL**. The generated query
and validation status are shown. For a data-changing statement, review the SQL
and select **Approve and execute** or **Reject**. Query rows and execution
status are displayed in the page.

## Run the command-line interface

```powershell
uv run python main.py
```

Enter a request at the prompt. If the statement changes data, review the SQL
printed in the terminal and enter `APPROVE` or `REJECT`. Enter `exit` or `quit`
to stop the application.

## Project layout

```text
Advanced_SQL_Agent/
├── approvals/       # Human approval interrupt
├── agent/           # LangGraph nodes, state, and routing
├── config/          # Environment-based database and LLM settings
├── database/        # Connection, schema inspection, and SQL execution
├── guardrails/      # SQL parsing and validation
├── main.py          # Agent setup and command-line interface
├── streamlit_app.py # Streamlit user interface
├── pyproject.toml   # Project metadata and dependencies
└── uv.lock          # Locked dependency versions
```

## Validation and security notes

The validator currently checks that a statement is supported, contains only
one SQL statement, and references known tables. It does not validate column
names or implement role-based user permissions. The user field in the UI is
not an authentication mechanism, and the permission hook currently allows
operations. Human approval is a workflow safeguard, not a substitute for
database authorization.

Use a dedicated PostgreSQL account with least-privilege grants, especially
because valid `SELECT` statements run without an approval prompt. Review
generated SQL before approving data-changing operations, and use a suitably
restricted database for development and testing.
