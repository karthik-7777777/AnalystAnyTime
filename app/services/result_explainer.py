
import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_groq import ChatGroq

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


def generate_explanation(
    question: str,
    sql: str,
    analysis: dict,
) -> str:
    """
    Explain DuckDB query results in simple, factual language.
    The LLM explains results; it does not perform calculations.
    """

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not configured.")

    llm = ChatGroq(
        model="openai/gpt-oss-20b",
        temperature=0,
        api_key=api_key,
    )

    # Send only the query results, not the entire uploaded dataset.
    prompt = f"""
You are the result-explanation component of AnalystAnyTime,
an AI-powered data analysis assistant.

Explain the actual SQL query results to the user in simple English.

USER QUESTION:
{question}

EXECUTED SQL:
{sql}

ACTUAL QUERY RESULTS:
{analysis}

RULES:
1. Use only the provided query results.
2. Do not invent numbers, facts, causes, or conclusions.
3. Do not claim the results prove something they do not establish.
4. Mention relevant values and rankings when useful.
5. If the result contains no rows, clearly say no matching results were found.
6. If there are many rows, summarize the most important findings.
7. Keep the explanation concise and easy to understand.
8. Do not generate SQL or execute another query.
9. Return only the explanation, without markdown code fences.
10.If needed you can draw table like structure for better representation of result to the user
11.the response should be in natural language
"""

    response = llm.invoke(prompt)
    explanation = response.content

    if not isinstance(explanation, str) or not explanation.strip():
        raise RuntimeError("The AI returned an empty explanation.")

    return explanation.strip()
