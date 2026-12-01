
from sqlalchemy import inspect


class SchemaInspector:

    def __init__(self, engine, schema="public"):
        self.engine = engine
        self.schema = schema
        self.inspector = inspect(engine)

    def get_table_names(self):
        return self.inspector.get_table_names(
            schema=self.schema
        )

    def get_columns(self, table_name):
        return self.inspector.get_columns(
            table_name,
            schema=self.schema
        )

    def get_table_schema(self, table_name):

        columns = self.get_columns(table_name)

        primary_keys = self.inspector.get_pk_constraint(
            table_name,
            schema=self.schema
        )

        foreign_keys = self.inspector.get_foreign_keys(
            table_name,
            schema=self.schema
        )

        return {
            "table_name": table_name,

            "columns": [
                {
                    "name": column["name"],
                    "type": str(column["type"]),
                    "nullable": column["nullable"],
                    "default": column.get("default")
                }
                for column in columns
            ],

            "primary_key": primary_keys,
            "foreign_keys": foreign_keys
        }

    def get_database_schema(self):

        table_names = self.get_table_names()

        return {
            table_name: self.get_table_schema(table_name)
            for table_name in table_names
        }
