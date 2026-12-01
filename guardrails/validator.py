
import sqlglot
from sqlglot import exp


class SQLValidator:

    def __init__(self, dialect="postgres", schema_name="public"):

        self.dialect = dialect
        self.schema_name = schema_name

        self.allowed_operations = {
            exp.Select: "SELECT",
            exp.Insert: "INSERT",
            exp.Update: "UPDATE",
            exp.Delete: "DELETE"
        }

    @staticmethod
    def _result(status, operation=None, message=None):

        return {
            "status": status,
            "operation": operation,
            "message": message
        }

    # --------------------------------------------------
    # SQL Parsing
    # --------------------------------------------------

    def _parse_query(self, query):

        statements = sqlglot.parse(
            query,
            read=self.dialect
        )

        statements = [s for s in statements if s is not None]

        if len(statements) != 1:
            raise ValueError(
                "Only one SQL statement is allowed"
            )

        return statements[0]

    # --------------------------------------------------
    # Syntax Validation
    # --------------------------------------------------

    def validate_syntax(self, query):

        try:
            self._parse_query(query)

            return self._result(
                "VALID",
                message="SQL syntax is valid"
            )

        except sqlglot.errors.ParseError as e:

            return self._result(
                "ERROR",
                message=f"SQL syntax error: {e}"
            )

        except ValueError as e:

            return self._result(
                "REJECT",
                message=str(e)
            )

    # --------------------------------------------------
    # Operation Validation
    # --------------------------------------------------

    def validate_operation(self, query):

        try:
            parsed = self._parse_query(query)

            for expression, operation in self.allowed_operations.items():

                if isinstance(parsed, expression):

                    return self._result(
                        "VALID",
                        operation,
                        "SQL operation is allowed"
                    )

            return self._result(
                "REJECT",
                message=f"SQL operation {type(parsed).__name__} is not allowed"
            )

        except sqlglot.errors.ParseError as e:

            return self._result("ERROR", message=str(e))

        except ValueError as e:

            return self._result("REJECT", message=str(e))

    # --------------------------------------------------
    # Table Validation
    # --------------------------------------------------

    def validate_tables(self, query, schema):

        try:
            parsed = self._parse_query(query)

            allowed_tables = set(schema.keys())

            # Exclude CTE names from physical table validation
            cte_names = {
                cte.alias_or_name.lower()
                for cte in parsed.find_all(exp.CTE)
            }

            referenced_tables = {
                table.name.lower(): table
                for table in parsed.find_all(exp.Table)
                if table.name.lower() not in cte_names
            }

            invalid_tables = []

            for table_name, table in referenced_tables.items():

                if table_name not in {
                    name.lower() for name in allowed_tables
                }:
                    invalid_tables.append(table_name)
                    continue

                # Reject explicitly qualified references to
                # a schema other than the configured schema.
                if table.db and table.db.lower() != self.schema_name.lower():
                    invalid_tables.append(
                        f"{table.db}.{table_name}"
                    )

            if invalid_tables:

                return self._result(
                    "REJECT",
                    message=f"Invalid tables: {', '.join(invalid_tables)}"
                )

            return self._result(
                "VALID",
                message="All tables are valid"
            )

        except sqlglot.errors.ParseError as e:

            return self._result("ERROR", message=str(e))

        except ValueError as e:

            return self._result("REJECT", message=str(e))

    # --------------------------------------------------
    # User Permission Validation
    # --------------------------------------------------

    def validate_user_permissions(self, operation, user):

        # Implement role-based permissions here.
        # Example: restrict DELETE to administrators.

        return True

    # --------------------------------------------------
    # Complete Query Validation
    # --------------------------------------------------

    def validate_query(self, query, schema, user_query=None):

        try:
            parsed = self._parse_query(query)

        except sqlglot.errors.ParseError as e:

            return self._result(
                "ERROR",
                message=f"SQL syntax error: {e}"
            )

        except ValueError as e:

            return self._result(
                "REJECT",
                message=str(e)
            )

        # 1. Validate operation

        operation = None

        for expression, operation_name in self.allowed_operations.items():

            if isinstance(parsed, expression):
                operation = operation_name
                break

        if operation is None:

            return self._result(
                "REJECT",
                message="SQL operation is not allowed"
            )

        # 2. Validate tables

        table_result = self.validate_tables(query, schema)

        if table_result["status"] != "VALID":

            return table_result

        # 3. Validate user permissions

        if not self.validate_user_permissions(operation, user_query):

            return self._result(
                "REJECT",
                operation,
                "User does not have permission"
            )

        # 4. Determine execution status

        if operation == "SELECT":

            return self._result(
                "ALLOW",
                operation,
                "SELECT query approved for execution"
            )

        return self._result(
            "APPROVAL_REQUIRED",
            operation,
            "User approval required for database modification"
        )
