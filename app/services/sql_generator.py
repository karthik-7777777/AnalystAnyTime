
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_groq import ChatGroq


PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


def generate_sql(question: str, df) -> str:
    """Generate a DuckDB SELECT query for the uploaded DataFrame."""

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not configured.")

    # Send column names and data types, not the entire dataset.
    schema = "\n".join(
        f"- {column}: {dtype}"
        for column, dtype in df.dtypes.items()
    )

    llm = ChatGroq(
        model="openai/gpt-oss-20b",
        temperature=0,
        api_key=api_key,
    )

    prompt = f"""
You generate SQL for DuckDB.

The uploaded dataset is available as a table named uploaded_data.

Dataset schema:
{schema}

User question:
{question}

Rules:
- Return exactly one SQL query, without Markdown or explanations.
- Generate read-only SELECT queries only.
- Use only the uploaded_data table and its actual column names.
- Quote column names with double quotes when needed.
- Do not use file-reading functions, external tables, or system tables.
- Do not use INSERT, UPDATE, DELETE, CREATE, DROP, COPY, ATTACH,
  INSTALL, LOAD, or any other modification command.
- Do not invent columns that are absent from the schema.
- Limit the result to at most 100 rows.
- Use DuckDB SQL syntax.

SQL:
"""

    response = llm.invoke(prompt)
    sql = response.content

    if not isinstance(sql, str) or not sql.strip():
        raise ValueError("The model did not generate a SQL query.")

    # Remove Markdown fences if the model unexpectedly adds them.
    sql = sql.strip()

    if sql.startswith("```"):
        lines = sql.splitlines()
        if lines and lines[-1].strip() == "```":
            lines = lines[1:-1]
        else:
            lines = lines[1:]
        sql = "\n".join(lines).strip()

    return sql
