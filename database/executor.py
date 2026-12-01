from sqlalchemy import text

class SQLExecutor:

    def __init__(self, engine):
        self.engine = engine

    def execute_query(self, query: str, params: dict | None = None):

        try:
            with self.engine.begin() as connection:

                result = connection.execute(
                    text(query),
                    params or {}
                )

                if result.returns_rows:
                    return {
                        "success": True,
                        "data": [dict(row) for row in result.mappings()],
                        "row_count": result.rowcount
                    }

                return {
                    "success": True,
                    "message": "Query executed successfully",
                    "rows_affected": result.rowcount
                }

        except Exception as e:

            return {
                "success": False,
                "error": str(e)
            }
