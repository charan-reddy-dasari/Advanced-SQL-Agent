from database.connection import engine
from sqlalchemy import text



class TransactionExecutor:

    def __init__(self, engine):
        self.engine = engine

    def execute_transaction(self, queries: list[dict]):

        try:
            with self.engine.begin() as connection:

                results = []

                for item in queries:

                    result = connection.execute(
                        text(item["query"]),
                        item.get("params", {})
                    )

                    if result.returns_rows:
                        results.append(
                            [dict(row) for row in result.mappings()]
                        )
                    else:
                        results.append({
                            "rows_affected": result.rowcount
                        })

            return {
                "success": True,
                "results": results
            }

        except Exception as e:

            return {
                "success": False,
                "error": str(e)
            }