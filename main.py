import threading
import uvicorn
import os
from dotenv import load_dotenv
from contextlib import asynccontextmanager
from fastapi import FastAPI
from pydantic import BaseModel
from tools.web_search import mcp
from agent.utility_agent import UtilityAgent

load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
try:
    from agents.mcp import MCPServerStreamableHttp as MCPServerHttp
except ImportError:
    try:
        from agents.mcp import MCPServerSse as MCPServerHttp
    except ImportError:
        from agents.mcp import MCPServerStdio as MCPServerHttp

api_key = OPENAI_API_KEY


def start_mcp_http_server():
    mcp.run(transport="http", host="0.0.0.0", port=8001)


@asynccontextmanager
async def lifespan(app: FastAPI):
    thread = threading.Thread(target=start_mcp_http_server, daemon=True)
    thread.start()
    yield


app = FastAPI(lifespan=lifespan)


class AgentQuery(BaseModel):
    question: str


class AgentResponse(BaseModel):
    agent_output: str


@app.post("/agent", response_model=AgentResponse)
async def agent_endpoint(q: AgentQuery):
    mcp_http = MCPServerHttp(
        params={
            "url": "http://localhost:8001/mcp/",
            "timeout": 30
        },
        name="utility-mcp",
        client_session_timeout_seconds=30.0
    )
    await mcp_http.connect()

    agent = UtilityAgent(mcp_http)
    answer = await agent.run(q.question)

    await mcp_http.cleanup()

    return AgentResponse(agent_output=answer)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
