
import duckdb
import pandas as pd
import sqlglot
from sqlglot import exp


MAX_RESULT_ROWS = 100

# Functions that could access external resources or generate
# expensive tables are not permitted.
BLOCKED_FUNCTIONS = {
    "read_csv",
    "read_csv_auto",
    "read_parquet",
    "parquet_scan",
    "read_json",
    "read_json_auto",
    "read_ndjson",
    "read_text",
    "read_blob",
    "read_xlsx",
    "glob",
    "query",
    "query_table",
    "sqlite_scan",
    "postgres_scan",
    "mysql_scan",
    "httpfs",
    "range",
    "generate_series",
    "nextval",
}

BLOCKED_NODE_TYPES = {
    "Insert",
    "Update",
    "Delete",
    "Create",
    "Drop",
    "Alter",
    "Merge",
    "Command",
    "Copy",
    "Attach",
    "Detach",
    "Pragma",
    "Transaction",
    "Use",
    "Set",
    "Grant",
    "Revoke",
}


def validate_sql(sql: str) -> str:
    """
    Validate SQL and allow one read-only query against
    uploaded_data, optionally using CTEs.
    """

    # 1. Parse the SQL.
    try:
        statements = [
            statement
            for statement in sqlglot.parse(sql, read="duckdb")
            if statement is not None
        ]
    except Exception as exc:
        raise ValueError("The generated SQL is invalid.") from exc

    # 2. Allow only one statement.
    if len(statements) != 1:
        raise ValueError("Only one SQL statement is allowed.")

    query = statements[0]

    # 3. Allow only read-only query roots.
    allowed_roots = (
        exp.Select,
        exp.Union,
        exp.Intersect,
        exp.Except,
    )

    if not isinstance(query, allowed_roots):
        raise ValueError("Only read-only SELECT queries are allowed.")

    # 4. Block prohibited operations and functions.
    for node in query.walk():

        if type(node).__name__ in BLOCKED_NODE_TYPES:
            raise ValueError("The SQL contains a prohibited operation.")

        if isinstance(node, exp.Func):
            if isinstance(node, exp.Anonymous):
                function_name = node.name.lower()
            else:
                function_name = node.sql_name().lower()

            if function_name in BLOCKED_FUNCTIONS:
                raise ValueError("The SQL contains a prohibited function.")

        # Reject table functions and qualified table names.
        if isinstance(node, exp.Table):
            if not isinstance(node.this, exp.Identifier):
                raise ValueError("Only the uploaded dataset can be queried.")

            if node.db or node.catalog:
                raise ValueError("External tables are not allowed.")

    # 5. Permit only uploaded_data and declared CTE names.
    cte_names = {
        cte.alias_or_name.lower()
        for cte in query.find_all(exp.CTE)
        if cte.alias_or_name
    }

    for table in query.find_all(exp.Table):
        table_name = table.name.lower()

        if table_name != "uploaded_data" and table_name not in cte_names:
            raise ValueError(
                "The SQL may query only the uploaded dataset."
            )

    # 6. Enforce a maximum result limit without increasing
    #    an existing smaller LIMIT.
    existing_limit = query.args.get("limit")

    if existing_limit is None:
        query = query.limit(MAX_RESULT_ROWS)

    else:
        limit_expression = existing_limit.expression

        if (
            not isinstance(limit_expression, exp.Literal)
            or not limit_expression.is_int
        ):
            raise ValueError(
                "SQL LIMIT must be a numeric constant."
            )

        requested_limit = int(limit_expression.this)

        if requested_limit < 0:
            raise ValueError("SQL LIMIT cannot be negative.")

        if requested_limit > MAX_RESULT_ROWS:
            query = query.limit(MAX_RESULT_ROWS)

    # Return the validated SQL for execution.
    return query.sql(dialect="duckdb")


def execute_sql(sql: str, df: pd.DataFrame) -> dict:
    """
    Validate and execute SQL against an in-memory DataFrame.
    """

    safe_sql = validate_sql(sql)

    connection = duckdb.connect(
        database=":memory:",
        config={
            "enable_external_access": "false",
            "autoload_known_extensions": "false",
            "autoinstall_known_extensions": "false",
        },
    )

    try:
        # Apply resource limits.
        connection.execute("SET memory_limit = '512MB'")
        connection.execute("SET threads = 2")

        # Expose only the uploaded DataFrame as a registered table.
        connection.register("uploaded_data", df)

        # Execute only validated SQL.
        cursor = connection.execute(safe_sql)

        columns = [item[0] for item in cursor.description]
        rows = cursor.fetchmany(MAX_RESULT_ROWS)

        # Convert the result into JSON-friendly Python values.
        result_df = pd.DataFrame(rows, columns=columns)

        result_df = result_df.astype(object).where(
            pd.notna(result_df),
            None,
        )

        return {
            "columns": columns,
            "rows": result_df.to_dict(orient="records"),
            "row_count": len(rows),
            "truncated": len(rows) == MAX_RESULT_ROWS,
        }

    except ValueError:
        raise

    except Exception as exc:
        raise ValueError(
            "The SQL could not be executed against this dataset. "
            "Check the question and available column names."
        ) from exc

    finally:
        connection.close()
