"""
FastAPI server with WebSocket support for real-time streaming.
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import asyncio
import json
from datetime import datetime
import uvicorn

from enterprise_graph import create_enterprise_graph
from hitl.approval_system import approval_manager
from observability.metrics import (
    request_count,
    active_sessions,
    system_info,
    track_agent_execution
)
from observability.logging import enterprise_logger
from config import settings
from prometheus_client import make_asgi_app


# Pydantic models
class ChatRequest(BaseModel):
    """Chat request model."""
    message: str = Field(..., description="User message")
    user_id: str = Field(default="default", description="User identifier")
    session_id: Optional[str] = Field(default=None, description="Session identifier")
    task_type: str = Field(default="general", description="Task type")
    requires_approval: bool = Field(default=False, description="Require human approval")
    stream: bool = Field(default=False, description="Stream response")


class ChatResponse(BaseModel):
    """Chat response model."""
    response: str
    session_id: str
    agent_path: List[str]
    processing_time: Dict[str, float]
    retrieved_documents: List[Dict[str, Any]]
    metadata: Dict[str, Any]


class ApprovalRequest(BaseModel):
    """Approval request model."""
    session_id: str
    approved: bool
    feedback: Optional[str] = None


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    timestamp: str
    version: str


# Create FastAPI app
app = FastAPI(
    title="Enterprise LangGraph Chatbot API",
    description="Production-ready chatbot with multi-agent, RAG, HITL, and streaming",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Prometheus metrics
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

# Initialize enterprise graph
graph = create_enterprise_graph(enable_hitl=True, enable_checkpointing=True)

# Set system info
system_info.info({
    "version": "1.0.0",
    "model": settings.openai_model,
    "hitl_enabled": str(settings.hitl_enabled)
})


# WebSocket connection manager
class ConnectionManager:
    """Manages WebSocket connections."""

    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, session_id: str, websocket: WebSocket):
        """Connect a new WebSocket."""
        await websocket.accept()
        self.active_connections[session_id] = websocket
        active_sessions.set(len(self.active_connections))

    def disconnect(self, session_id: str):
        """Disconnect a WebSocket."""
        if session_id in self.active_connections:
            del self.active_connections[session_id]
        active_sessions.set(len(self.active_connections))

    async def send_message(self, session_id: str, message: dict):
        """Send message to specific session."""
        if session_id in self.active_connections:
            await self.active_connections[session_id].send_json(message)


manager = ConnectionManager()


# API endpoints
@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now().isoformat(),
        version="1.0.0"
    )


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Synchronous chat endpoint.

    Args:
        request: Chat request

    Returns:
        Chat response
    """
    start_time = datetime.now()

    try:
        # Track request
        request_count.labels(
            user_id=request.user_id,
            agent="api",
            status="started"
        ).inc()

        # Invoke graph
        result = graph.invoke(
            message=request.message,
            user_id=request.user_id,
            session_id=request.session_id,
            task_type=request.task_type,
            requires_approval=request.requires_approval
        )

        # Extract response
        response_text = ""
        if result.get("messages"):
            last_message = result["messages"][-1]
            response_text = last_message.content if hasattr(last_message, "content") else str(last_message)

        # Calculate processing time
        processing_time_seconds = (datetime.now() - start_time).total_seconds()

        # Log request
        enterprise_logger.log_request(
            user_id=request.user_id,
            session_id=result.get("session_id", "unknown"),
            message=request.message,
            response_time=processing_time_seconds
        )

        # Track success
        request_count.labels(
            user_id=request.user_id,
            agent="api",
            status="success"
        ).inc()

        return ChatResponse(
            response=response_text,
            session_id=result.get("session_id", ""),
            agent_path=result.get("agent_path", []),
            processing_time=result.get("processing_time", {}),
            retrieved_documents=result.get("retrieved_documents", []),
            metadata={
                "pii_detected": result.get("pii_detected", False),
                "compliance_flags": result.get("compliance_flags", []),
                "total_processing_time": processing_time_seconds
            }
        )

    except Exception as e:
        request_count.labels(
            user_id=request.user_id,
            agent="api",
            status="error"
        ).inc()

        enterprise_logger.log_error(
            error_type=type(e).__name__,
            error_message=str(e),
            context={"user_id": request.user_id, "message": request.message}
        )

        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    """
    Streaming chat endpoint using Server-Sent Events.

    Args:
        request: Chat request

    Returns:
        Streaming response
    """
    async def event_generator():
        try:
            async for update in graph.astream(
                message=request.message,
                user_id=request.user_id,
                session_id=request.session_id,
                task_type=request.task_type,
                requires_approval=request.requires_approval
            ):
                # Format as SSE
                data = json.dumps(update)
                yield f"data: {data}\n\n"

            yield "data: [DONE]\n\n"

        except Exception as e:
            error_data = json.dumps({"error": str(e)})
            yield f"data: {error_data}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream"
    )


@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    """
    WebSocket endpoint for real-time bidirectional communication.

    Args:
        websocket: WebSocket connection
        session_id: Session identifier
    """
    await manager.connect(session_id, websocket)

    try:
        while True:
            # Receive message
            data = await websocket.receive_json()
            message = data.get("message", "")
            user_id = data.get("user_id", "default")

            # Send acknowledgment
            await manager.send_message(session_id, {
                "type": "ack",
                "message": "Processing your request..."
            })

            # Stream responses
            async for update in graph.astream(
                message=message,
                user_id=user_id,
                session_id=session_id
            ):
                await manager.send_message(session_id, {
                    "type": "update",
                    "data": update
                })

            # Send completion
            await manager.send_message(session_id, {
                "type": "complete",
                "message": "Request completed"
            })

    except WebSocketDisconnect:
        manager.disconnect(session_id)
    except Exception as e:
        await manager.send_message(session_id, {
            "type": "error",
            "error": str(e)
        })
        manager.disconnect(session_id)


@app.get("/approvals/pending")
async def get_pending_approvals():
    """Get all pending approval requests."""
    pending = approval_manager.get_pending_requests()
    return {
        "count": len(pending),
        "requests": [req.to_dict() for req in pending]
    }


@app.post("/approvals/respond")
async def respond_to_approval(request: ApprovalRequest):
    """
    Respond to an approval request.

    Args:
        request: Approval response

    Returns:
        Success status
    """
    try:
        if request.approved:
            success = approval_manager.approve(
                request.session_id,
                approved_by="api_user",
                feedback=request.feedback
            )
        else:
            success = approval_manager.reject(
                request.session_id,
                rejected_by="api_user",
                feedback=request.feedback
            )

        if not success:
            raise HTTPException(status_code=404, detail="Approval request not found")

        # Resume graph execution
        result = graph.resume_after_approval(
            session_id=request.session_id,
            approved=request.approved,
            feedback=request.feedback
        )

        return {
            "status": "success",
            "resumed": True,
            "result": result
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/knowledge/add")
async def add_knowledge(documents: List[Dict[str, Any]]):
    """
    Add documents to knowledge base.

    Args:
        documents: List of documents with 'content' and 'metadata'

    Returns:
        Document IDs
    """
    try:
        ids = graph.rag_agent.add_knowledge(documents)
        return {
            "status": "success",
            "document_ids": ids,
            "count": len(ids)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/knowledge/search")
async def search_knowledge(query: str, k: int = 5):
    """
    Search knowledge base.

    Args:
        query: Search query
        k: Number of results

    Returns:
        Relevant documents
    """
    try:
        results = graph.rag_agent.search_knowledge(query, k=k)
        return {
            "query": query,
            "results": results,
            "count": len(results)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/graph/visualization")
async def get_graph_visualization():
    """Get graph visualization in Mermaid format."""
    return {
        "format": "mermaid",
        "diagram": graph.get_graph_visualization()
    }


def start_server():
    """Start the FastAPI server."""
    uvicorn.run(
        "api.server:app",
        host=settings.api_host,
        port=settings.api_port,
        workers=settings.api_workers,
        reload=False
    )


if __name__ == "__main__":
    start_server()
