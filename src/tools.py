import sqlite3
from langchain_core.tools import tool

DB_PATH = "techgear.db"

@tool
def list_tables():
    """Returns a list of all table names in the database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [row[0] for row in cursor.fetchall()]
    conn.close()
    return ", ".join(tables)

@tool
def get_schema(table_name: str):
    """
    Returns the schema (column names and types) for a specific table.
    Use this to understand the table structure before querying.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table_name});")
    columns = cursor.fetchall()
    conn.close()
    
    if not columns:
        return f"Error: Table '{table_name}' does not exist."
    
    schema_str = [f"{col[1]} ({col[2]})" for col in columns]
    return f"Schema for {table_name}: " + ", ".join(schema_str)

@tool
def run_query(query: str):
    """
    Executes a SQLite query and returns the results.
    Input must be a valid SQL string.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        cursor.execute(query)
        result = cursor.fetchall()
        conn.commit()
        conn.close()
        return str(result)
    except Exception as e:
        conn.close()
        return f"SQL Error: {str(e)}"