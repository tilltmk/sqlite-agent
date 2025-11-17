"""
SQLite Tool for AI Agent
Provides safe database query capabilities with schema introspection.
"""

import sqlite3
import json
from typing import Dict, List, Any, Optional
from pathlib import Path


class SQLiteTool:
    """Tool for safely querying SQLite databases."""

    def __init__(self, db_path: str = "data.db"):
        """
        Initialize SQLite tool.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self._ensure_db_exists()

    def _ensure_db_exists(self):
        """Create database file if it doesn't exist."""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        conn.close()

    def get_schema(self) -> Dict[str, Any]:
        """
        Get complete database schema information.

        Returns:
            Dictionary containing all tables and their schemas
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Get all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
        tables = [row[0] for row in cursor.fetchall()]

        schema = {}
        for table in tables:
            # Get column information
            cursor.execute(f"PRAGMA table_info({table})")
            columns = []
            for col in cursor.fetchall():
                columns.append({
                    "name": col[1],
                    "type": col[2],
                    "nullable": not col[3],
                    "primary_key": bool(col[5])
                })
            schema[table] = columns

        conn.close()
        return schema

    def list_tables(self) -> List[str]:
        """
        List all tables in the database.

        Returns:
            List of table names
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
        tables = [row[0] for row in cursor.fetchall()]
        conn.close()
        return tables

    def describe_table(self, table_name: str) -> List[Dict[str, Any]]:
        """
        Get detailed information about a specific table.

        Args:
            table_name: Name of the table to describe

        Returns:
            List of column information dictionaries
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        try:
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = []
            for col in cursor.fetchall():
                columns.append({
                    "name": col[1],
                    "type": col[2],
                    "nullable": not col[3],
                    "default": col[4],
                    "primary_key": bool(col[5])
                })
            return columns
        finally:
            conn.close()

    def execute_query(self, query: str, max_results: int = 5) -> Dict[str, Any]:
        """
        Execute a SELECT query safely.

        Args:
            query: SQL query to execute (must be SELECT)
            max_results: Maximum number of results to return

        Returns:
            Dictionary with columns and rows
        """
        # Security check: only allow SELECT statements
        query_upper = query.strip().upper()
        if not query_upper.startswith('SELECT'):
            return {
                "error": "Only SELECT queries are allowed for security reasons",
                "columns": [],
                "rows": []
            }

        # Check for dangerous keywords
        dangerous_keywords = ['DROP', 'DELETE', 'INSERT', 'UPDATE', 'ALTER', 'CREATE', 'TRUNCATE']
        for keyword in dangerous_keywords:
            if keyword in query_upper:
                return {
                    "error": f"Query contains forbidden keyword: {keyword}",
                    "columns": [],
                    "rows": []
                }

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        try:
            # Add LIMIT if not present
            if 'LIMIT' not in query_upper:
                query = f"{query.rstrip(';')} LIMIT {max_results}"

            cursor.execute(query)
            columns = [desc[0] for desc in cursor.description] if cursor.description else []
            rows = cursor.fetchall()

            return {
                "columns": columns,
                "rows": rows,
                "row_count": len(rows)
            }
        except Exception as e:
            return {
                "error": str(e),
                "columns": [],
                "rows": []
            }
        finally:
            conn.close()

    def get_tool_definition(self) -> Dict[str, Any]:
        """
        Get the tool definition for Ollama function calling.

        Returns:
            Tool definition dictionary
        """
        return {
            "type": "function",
            "function": {
                "name": "query_database",
                "description": "Execute a SELECT query on the SQLite database. Returns column names and rows. Only SELECT queries are allowed for security. Always LIMIT results to 5 unless user specifies otherwise.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The SELECT SQL query to execute"
                        },
                        "max_results": {
                            "type": "integer",
                            "description": "Maximum number of results to return (default: 5)",
                            "default": 5
                        }
                    },
                    "required": ["query"]
                }
            }
        }

    def get_schema_tool_definition(self) -> Dict[str, Any]:
        """Get schema inspection tool definition."""
        return {
            "type": "function",
            "function": {
                "name": "get_database_schema",
                "description": "Get the complete database schema showing all tables and their columns with types. Use this to understand the database structure before querying.",
                "parameters": {
                    "type": "object",
                    "properties": {}
                }
            }
        }

    def create_sample_data(self):
        """Create sample database with example data."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Create customers table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                country TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Create orders table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER,
                product TEXT NOT NULL,
                quantity INTEGER,
                price REAL,
                order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id) REFERENCES customers(id)
            )
        ''')

        # Insert sample customers
        customers = [
            ('Alice Mueller', 'alice@example.com', 'Germany'),
            ('Bob Smith', 'bob@example.com', 'USA'),
            ('Charlie Brown', 'charlie@example.com', 'UK'),
            ('Diana Prince', 'diana@example.com', 'France'),
            ('Eva Green', 'eva@example.com', 'Germany')
        ]

        cursor.executemany('INSERT OR IGNORE INTO customers (name, email, country) VALUES (?, ?, ?)', customers)

        # Insert sample orders
        orders = [
            (1, 'Laptop', 1, 999.99),
            (1, 'Mouse', 2, 25.50),
            (2, 'Keyboard', 1, 75.00),
            (3, 'Monitor', 2, 350.00),
            (4, 'Laptop', 1, 1299.99),
            (5, 'Headphones', 1, 150.00),
            (2, 'Webcam', 1, 89.99),
            (3, 'USB Cable', 5, 12.99)
        ]

        cursor.executemany('INSERT INTO orders (customer_id, product, quantity, price) VALUES (?, ?, ?, ?)', orders)

        conn.commit()
        conn.close()
