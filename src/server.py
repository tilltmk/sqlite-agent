"""
FastAPI web server for SQLite Agent with streaming support.
"""

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import json
from typing import Optional
from pathlib import Path

from .agent import SQLiteAgent


# Create FastAPI app
app = FastAPI(
    title="SQLite AI Agent",
    description="AI Agent with SQLite database access via Ollama",
    version="1.0.0"
)

# Setup templates
templates_dir = Path(__file__).parent.parent / "templates"
templates = Jinja2Templates(directory=str(templates_dir))

# Global agent instance
agent: Optional[SQLiteAgent] = None


class ChatRequest(BaseModel):
    """Chat request model."""
    message: str
    model: str = "llama3.2"


class InitRequest(BaseModel):
    """Initialization request model."""
    model: str = "llama3.2"
    db_path: str = "data.db"
    create_sample_data: bool = False


@app.on_event("startup")
async def startup_event():
    """Initialize agent on startup."""
    global agent
    agent = SQLiteAgent(model="llama3.2", db_path="data.db")
    print("SQLite Agent initialized")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Serve the main page."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/init")
async def initialize_agent(init_req: InitRequest):
    """
    Initialize or reinitialize the agent.

    Args:
        init_req: Initialization parameters

    Returns:
        Status message
    """
    global agent
    agent = SQLiteAgent(model=init_req.model, db_path=init_req.db_path)

    if init_req.create_sample_data:
        agent.initialize_sample_data()

    return {
        "status": "success",
        "message": f"Agent initialized with model: {init_req.model}",
        "db_path": init_req.db_path
    }


@app.post("/api/chat/stream")
async def chat_stream(chat_req: ChatRequest):
    """
    Stream chat responses from the agent.

    Args:
        chat_req: Chat request with user message

    Returns:
        Server-Sent Events stream
    """
    global agent

    if agent is None:
        agent = SQLiteAgent(model=chat_req.model)

    async def event_generator():
        """Generate SSE events from agent responses."""
        try:
            async for chunk in agent.chat_stream(chat_req.message):
                # Format as SSE
                event_data = json.dumps(chunk)
                yield f"data: {event_data}\n\n"

        except Exception as e:
            error_data = json.dumps({
                "type": "error",
                "content": f"Error: {str(e)}"
            })
            yield f"data: {error_data}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@app.post("/api/reset")
async def reset_conversation():
    """Reset the conversation history."""
    global agent
    if agent:
        agent.reset_conversation()
        return {"status": "success", "message": "Conversation reset"}
    return {"status": "error", "message": "Agent not initialized"}


@app.get("/api/schema")
async def get_schema():
    """Get database schema."""
    global agent
    if agent:
        schema = agent.db_tool.get_schema()
        tables = agent.db_tool.list_tables()
        return {
            "status": "success",
            "schema": schema,
            "tables": tables
        }
    return {"status": "error", "message": "Agent not initialized"}


@app.get("/api/history")
async def get_history():
    """Get conversation history."""
    global agent
    if agent:
        return {
            "status": "success",
            "history": agent.get_conversation_history()
        }
    return {"status": "error", "message": "Agent not initialized"}


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "agent_initialized": agent is not None
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
