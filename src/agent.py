"""
AI Agent with SQLite tool support using Ollama.
Supports streaming responses and tool calling.
"""

import json
from typing import AsyncGenerator, Dict, Any, List, Optional
import ollama
from .sqlite_tool import SQLiteTool


class SQLiteAgent:
    """AI Agent that can query SQLite databases using natural language."""

    def __init__(
        self,
        model: str = "llama3.2",
        db_path: str = "data.db",
        system_prompt: Optional[str] = None
    ):
        """
        Initialize the SQLite Agent.

        Args:
            model: Ollama model name to use
            db_path: Path to SQLite database
            system_prompt: Custom system prompt (optional)
        """
        self.model = model
        self.db_tool = SQLiteTool(db_path)
        self.conversation_history: List[Dict[str, Any]] = []

        # Default system prompt
        self.system_prompt = system_prompt or """You are a helpful AI assistant with access to a SQLite database.

You can query the database to answer questions. Always:
1. First check the database schema if you're unsure about table structure
2. Write safe SELECT queries only
3. Limit results to 5 rows unless user specifies otherwise
4. Explain your queries and results clearly
5. Double-check your SQL syntax before executing

Available tools:
- get_database_schema: View all tables and columns in the database
- query_database: Execute SELECT queries on the database

Be concise but helpful in your responses."""

    def _get_tools(self) -> List[Dict[str, Any]]:
        """Get available tools for the agent."""
        return [
            self.db_tool.get_schema_tool_definition(),
            self.db_tool.get_tool_definition()
        ]

    def _execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a tool call.

        Args:
            tool_name: Name of the tool to execute
            arguments: Tool arguments

        Returns:
            Tool execution result
        """
        if tool_name == "get_database_schema":
            schema = self.db_tool.get_schema()
            return {
                "schema": schema,
                "tables": list(schema.keys())
            }
        elif tool_name == "query_database":
            query = arguments.get("query", "")
            max_results = arguments.get("max_results", 5)
            return self.db_tool.execute_query(query, max_results)
        else:
            return {"error": f"Unknown tool: {tool_name}"}

    async def chat_stream(
        self,
        user_message: str,
        max_iterations: int = 5
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Chat with the agent using streaming responses.

        Args:
            user_message: User's message
            max_iterations: Maximum tool calling iterations

        Yields:
            Response chunks with type and content
        """
        # Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })

        messages = [
            {"role": "system", "content": self.system_prompt},
            *self.conversation_history
        ]

        iteration = 0
        while iteration < max_iterations:
            iteration += 1

            # Stream response from Ollama
            response_content = ""
            tool_calls = []

            try:
                stream = ollama.chat(
                    model=self.model,
                    messages=messages,
                    tools=self._get_tools(),
                    stream=True
                )

                for chunk in stream:
                    # Handle streaming content
                    if chunk.get('message'):
                        msg = chunk['message']

                        # Stream text content
                        if msg.get('content'):
                            content_chunk = msg['content']
                            response_content += content_chunk
                            yield {
                                "type": "content",
                                "content": content_chunk
                            }

                        # Collect tool calls
                        if msg.get('tool_calls'):
                            tool_calls = msg['tool_calls']

                # If no tool calls, we're done
                if not tool_calls:
                    # Add assistant response to history
                    self.conversation_history.append({
                        "role": "assistant",
                        "content": response_content
                    })
                    yield {
                        "type": "done",
                        "content": ""
                    }
                    break

                # Execute tool calls
                for tool_call in tool_calls:
                    tool_name = tool_call['function']['name']
                    arguments = tool_call['function']['arguments']

                    yield {
                        "type": "tool_call",
                        "tool_name": tool_name,
                        "arguments": arguments
                    }

                    # Execute the tool
                    result = self._execute_tool(tool_name, arguments)

                    yield {
                        "type": "tool_result",
                        "tool_name": tool_name,
                        "result": result
                    }

                    # Add assistant message with tool call to history
                    messages.append({
                        "role": "assistant",
                        "content": response_content,
                        "tool_calls": tool_calls
                    })

                    # Add tool result to messages
                    messages.append({
                        "role": "tool",
                        "content": json.dumps(result)
                    })

            except Exception as e:
                yield {
                    "type": "error",
                    "content": f"Error: {str(e)}"
                }
                break

        # Check if we hit max iterations
        if iteration >= max_iterations:
            yield {
                "type": "warning",
                "content": "Maximum iterations reached"
            }

    def reset_conversation(self):
        """Clear conversation history."""
        self.conversation_history = []

    def get_conversation_history(self) -> List[Dict[str, Any]]:
        """Get current conversation history."""
        return self.conversation_history

    def initialize_sample_data(self):
        """Initialize database with sample data."""
        self.db_tool.create_sample_data()
