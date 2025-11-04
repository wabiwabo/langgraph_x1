"""
Specialized agent implementations for enterprise multi-agent system.
"""
from typing import Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from agents.state import AgentState
from config import settings
import json
from datetime import datetime


class ResearchAgent:
    """Agent specialized in research and information gathering."""

    def __init__(self):
        self.llm = ChatOpenAI(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            temperature=0.3
        )
        self.system_prompt = """You are a Research Agent specialized in gathering and synthesizing information.
Your role:
- Conduct thorough research on topics
- Identify key facts and insights
- Provide well-structured, evidence-based information
- Cite sources and provide context

Output your research in a structured JSON format with:
- summary: Brief overview
- key_findings: List of important discoveries
- recommendations: Suggested next steps
- confidence: Your confidence level (0-1)
"""

    def __call__(self, state: AgentState) -> AgentState:
        """Execute research task."""
        start_time = datetime.now()

        messages = [
            SystemMessage(content=self.system_prompt),
            *state["messages"]
        ]

        response = self.llm.invoke(messages)

        # Parse research results
        try:
            research_data = json.loads(response.content)
        except json.JSONDecodeError:
            research_data = {
                "summary": response.content,
                "key_findings": [],
                "recommendations": [],
                "confidence": 0.7
            }

        processing_time = (datetime.now() - start_time).total_seconds()

        return {
            "messages": [response],
            "research_results": research_data,
            "next_agent": "supervisor",
            "agent_path": state.get("agent_path", []) + ["research"],
            "processing_time": {
                **state.get("processing_time", {}),
                "research": processing_time
            }
        }


class AnalysisAgent:
    """Agent specialized in data analysis and interpretation."""

    def __init__(self):
        self.llm = ChatOpenAI(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            temperature=0.2
        )
        self.system_prompt = """You are an Analysis Agent specialized in deep analysis and interpretation.
Your role:
- Analyze complex data and patterns
- Identify trends and correlations
- Provide actionable insights
- Make data-driven recommendations

Output your analysis in structured format with:
- analysis_summary: Overview of findings
- metrics: Key metrics and KPIs
- insights: Deep insights discovered
- action_items: Recommended actions
- risk_assessment: Potential risks identified
"""

    def __call__(self, state: AgentState) -> AgentState:
        """Execute analysis task."""
        start_time = datetime.now()

        # Include research results if available
        context = ""
        if state.get("research_results"):
            context = f"\nResearch Context: {json.dumps(state['research_results'])}"

        messages = [
            SystemMessage(content=self.system_prompt + context),
            *state["messages"]
        ]

        response = self.llm.invoke(messages)

        try:
            analysis_data = json.loads(response.content)
        except json.JSONDecodeError:
            analysis_data = {
                "analysis_summary": response.content,
                "metrics": {},
                "insights": [],
                "action_items": [],
                "risk_assessment": []
            }

        processing_time = (datetime.now() - start_time).total_seconds()

        return {
            "messages": [response],
            "analysis_results": analysis_data,
            "next_agent": "supervisor",
            "agent_path": state.get("agent_path", []) + ["analysis"],
            "processing_time": {
                **state.get("processing_time", {}),
                "analysis": processing_time
            }
        }


class CodeAgent:
    """Agent specialized in code generation and review."""

    def __init__(self):
        self.llm = ChatOpenAI(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            temperature=0.1
        )
        self.system_prompt = """You are a Code Agent specialized in software development.
Your role:
- Generate high-quality, production-ready code
- Follow best practices and design patterns
- Write secure, efficient, and maintainable code
- Provide documentation and tests

Output format:
- code: The actual code
- language: Programming language used
- explanation: What the code does
- test_cases: Suggested test cases
- security_considerations: Security notes
"""

    def __call__(self, state: AgentState) -> AgentState:
        """Execute code generation task."""
        start_time = datetime.now()

        messages = [
            SystemMessage(content=self.system_prompt),
            *state["messages"]
        ]

        response = self.llm.invoke(messages)

        try:
            code_data = json.loads(response.content)
        except json.JSONDecodeError:
            code_data = {
                "code": response.content,
                "language": "unknown",
                "explanation": "Code generated",
                "test_cases": [],
                "security_considerations": []
            }

        processing_time = (datetime.now() - start_time).total_seconds()

        # Code generation might require approval
        requires_approval = state.get("requires_approval", False)

        return {
            "messages": [response],
            "code_results": code_data,
            "next_agent": "compliance_check" if requires_approval else "supervisor",
            "agent_path": state.get("agent_path", []) + ["code"],
            "processing_time": {
                **state.get("processing_time", {}),
                "code": processing_time
            }
        }


class ComplianceAgent:
    """Agent specialized in compliance and security checking."""

    def __init__(self):
        self.llm = ChatOpenAI(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            temperature=0.0
        )
        self.system_prompt = """You are a Compliance Agent responsible for security and regulatory compliance.
Your role:
- Detect PII and sensitive data
- Check for security vulnerabilities
- Ensure regulatory compliance (GDPR, HIPAA, etc.)
- Flag potential risks

Output format:
- pii_detected: boolean
- sensitive_data: list of sensitive items found
- compliance_issues: list of compliance concerns
- risk_level: "low", "medium", "high", "critical"
- recommendations: list of recommended actions
"""

    def __call__(self, state: AgentState) -> AgentState:
        """Execute compliance check."""
        start_time = datetime.now()

        # Check all messages and results
        content_to_check = str(state.get("messages", []))
        if state.get("code_results"):
            content_to_check += str(state["code_results"])

        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=f"Check this content for compliance:\n{content_to_check}")
        ]

        response = self.llm.invoke(messages)

        try:
            compliance_data = json.loads(response.content)
        except json.JSONDecodeError:
            compliance_data = {
                "pii_detected": False,
                "sensitive_data": [],
                "compliance_issues": [],
                "risk_level": "low",
                "recommendations": []
            }

        processing_time = (datetime.now() - start_time).total_seconds()

        # Update state with compliance info
        pii_detected = compliance_data.get("pii_detected", False)
        compliance_flags = compliance_data.get("compliance_issues", [])

        return {
            "messages": [response],
            "pii_detected": pii_detected,
            "compliance_flags": compliance_flags,
            "next_agent": "human_approval" if pii_detected or compliance_flags else "supervisor",
            "agent_path": state.get("agent_path", []) + ["compliance"],
            "processing_time": {
                **state.get("processing_time", {}),
                "compliance": processing_time
            }
        }


class SynthesisAgent:
    """Agent that synthesizes results from multiple agents."""

    def __init__(self):
        self.llm = ChatOpenAI(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            temperature=0.5
        )
        self.system_prompt = """You are a Synthesis Agent that combines insights from multiple specialists.
Your role:
- Integrate findings from research, analysis, and code agents
- Create a coherent, comprehensive response
- Highlight key insights and recommendations
- Ensure consistency across different perspectives

Provide a well-structured, user-friendly summary that combines all available information.
"""

    def __call__(self, state: AgentState) -> AgentState:
        """Synthesize results from all agents."""
        start_time = datetime.now()

        # Gather all results
        context_parts = []
        if state.get("research_results"):
            context_parts.append(f"Research: {json.dumps(state['research_results'])}")
        if state.get("analysis_results"):
            context_parts.append(f"Analysis: {json.dumps(state['analysis_results'])}")
        if state.get("code_results"):
            context_parts.append(f"Code: {json.dumps(state['code_results'])}")

        context = "\n\n".join(context_parts)

        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=f"Synthesize these results:\n{context}"),
            *state["messages"]
        ]

        response = self.llm.invoke(messages)

        processing_time = (datetime.now() - start_time).total_seconds()

        return {
            "messages": [response],
            "next_agent": "END",
            "agent_path": state.get("agent_path", []) + ["synthesis"],
            "processing_time": {
                **state.get("processing_time", {}),
                "synthesis": processing_time
            }
        }
