"""
Supervisor agent that orchestrates multi-agent collaboration.
"""
from typing import Literal
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from agents.state import AgentState
from config import settings
import json


class SupervisorAgent:
    """Supervisor agent that routes tasks to specialist agents."""

    def __init__(self):
        """Initialize supervisor agent."""
        self.llm = ChatOpenAI(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            temperature=0.1
        )

        self.system_prompt = """You are a Supervisor Agent responsible for routing tasks to specialist agents.

Available specialist agents:
1. research - For gathering information, conducting research, finding facts
2. analysis - For analyzing data, identifying patterns, providing insights
3. code - For generating code, debugging, code reviews
4. rag - For questions that require knowledge base lookup
5. synthesis - For combining results and creating final responses
6. compliance - For security and compliance checks

Your task:
- Analyze the user's request
- Determine which specialist agent(s) should handle it
- Consider if multiple agents need to collaborate
- Route to the most appropriate agent

Respond in JSON format:
{
    "next_agent": "agent_name",
    "reasoning": "why this agent was selected",
    "requires_followup": true/false,
    "followup_agents": ["agent1", "agent2"]
}

Special routing rules:
- If code is being generated, always route through compliance after
- For complex queries, start with research or rag, then route to analysis
- Always end with synthesis if multiple agents were involved
"""

    def __call__(self, state: AgentState) -> AgentState:
        """Route to appropriate agent based on task."""

        # Check if we're in a multi-agent workflow
        agent_path = state.get("agent_path", [])

        # If we have results from multiple agents, synthesize
        has_multiple_results = sum([
            bool(state.get("research_results")),
            bool(state.get("analysis_results")),
            bool(state.get("code_results"))
        ]) > 1

        if has_multiple_results and "synthesis" not in agent_path:
            return {
                "next_agent": "synthesis"
            }

        # Get last user message
        user_messages = [m for m in state["messages"] if hasattr(m, "type") and m.type == "human"]
        if not user_messages:
            return {"next_agent": "END"}

        last_message = user_messages[-1].content

        # Build context about what's been done
        context = f"Agent path so far: {agent_path}\n"
        if state.get("research_results"):
            context += "Research completed. "
        if state.get("analysis_results"):
            context += "Analysis completed. "
        if state.get("code_results"):
            context += "Code generated. "

        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=f"{context}\n\nUser request: {last_message}")
        ]

        response = self.llm.invoke(messages)

        try:
            decision = json.loads(response.content)
            next_agent = decision.get("next_agent", "synthesis")
        except json.JSONDecodeError:
            # Default routing based on keywords
            next_agent = self._fallback_routing(last_message, agent_path)

        return {
            "next_agent": next_agent
        }

    def _fallback_routing(self, message: str, agent_path: list) -> str:
        """Fallback routing logic based on keywords."""
        message_lower = message.lower()

        # Avoid loops
        if len(agent_path) > 5:
            return "synthesis"

        # Keyword-based routing
        if any(word in message_lower for word in ["research", "find", "search", "lookup", "what is"]):
            if "research" not in agent_path:
                return "rag"  # Try knowledge base first
            return "research"

        if any(word in message_lower for word in ["analyze", "compare", "evaluate", "assess"]):
            if "analysis" not in agent_path:
                return "analysis"

        if any(word in message_lower for word in ["code", "program", "function", "script", "implement"]):
            if "code" not in agent_path:
                return "code"

        # Default to synthesis if we've done some work
        if agent_path:
            return "synthesis"

        # First interaction - use RAG
        return "rag"


def route_to_agent(state: AgentState) -> Literal["research", "analysis", "code", "rag", "compliance", "synthesis", "human_approval", "END"]:
    """
    Routing function for conditional edges in LangGraph.

    Args:
        state: Current agent state

    Returns:
        Name of next agent to route to
    """
    next_agent = state.get("next_agent", "END")

    # Handle special routing
    if next_agent == "END":
        return "END"

    # Validate agent name
    valid_agents = ["research", "analysis", "code", "rag", "compliance", "synthesis", "human_approval"]
    if next_agent not in valid_agents:
        return "synthesis"  # Default to synthesis for invalid routes

    return next_agent
