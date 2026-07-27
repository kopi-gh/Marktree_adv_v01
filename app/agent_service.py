from __future__ import annotations

import json
import os
from typing import Any

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from agents import Agent, Runner
from agents.mcp import MCPServerStreamableHttp, MCPServerStreamableHttpParams

from app.llm_client import reduce_analysis_for_llm
from app.skill_loader import load_skill


load_dotenv()


class Recommendation(BaseModel):
    target: str = Field(description="Search term or keyword this recommendation targets")
    action: str = Field(description="Recommended action, e.g. negative_candidate, decrease_bid, increase_bid, monitor")
    reason: str = Field(description="Reason for the recommendation")
    confidence: str = Field(description="Confidence level: low, medium, or high")
    evidence: str = Field(description="Relevant report evidence supporting this recommendation")
    knowledge_sources: list[str] = Field(default_factory=list, description="Knowledge files referenced")


class AgentReport(BaseModel):
    executive_summary: str = Field(description="Overall PPC diagnosis")
    recommendations: list[Recommendation] = Field(description="List of actionable recommendations")
    limitations: list[str] = Field(description="Data or analysis limitations")
    risks: list[str] = Field(description="Risks associated with the recommendations")
    tools_used: list[str] = Field(description="MCP tools called during analysis")


def _get_mcp_server() -> MCPServerStreamableHttp:
    """Create an MCP server connection using Streamable HTTP."""
    mcp_url = os.getenv("MCP_SERVER_URL", "http://127.0.0.1:8001/mcp")
    return MCPServerStreamableHttp(
        params=MCPServerStreamableHttpParams(url=mcp_url),
        name="amazon-ppc-knowledge",
    )


async def run_ppc_advisor_agent(analysis: dict[str, Any]) -> dict[str, Any]:
    """Run the Amazon PPC Advisor Agent with MCP knowledge search.

    Args:
        analysis: The full pandas analysis result.

    Returns:
        Structured agent report as a dictionary.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is missing. Please add it to your .env file.")

    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

    # Load skill instructions
    skill_text = load_skill()

    # Reduce analysis data for the agent
    reduced = reduce_analysis_for_llm(analysis)

    # Create MCP connection
    mcp_server = _get_mcp_server()

    # Create the agent
    agent = Agent(
        name="Amazon PPC Advisor Agent",
        instructions=skill_text,
        model=model,
        mcp_servers=[mcp_server],
        output_type=AgentReport,
    )

    # Build the user prompt
    user_prompt = f"""Analyze the following Amazon Ads search term report data and generate PPC optimization recommendations.

Before making recommendations, search the knowledge base using the search_ads_knowledge tool to find relevant PPC best practices.

Report data:
{json.dumps(reduced, ensure_ascii=False, indent=2)}

Requirements:
- Call search_ads_knowledge at least once to retrieve relevant knowledge.
- Include knowledge_sources in your recommendations when retrieval succeeds.
- Provide confidence levels for each recommendation.
- State limitations and risks clearly.
"""

    try:
        async with mcp_server:
            result = await Runner.run(agent, input=user_prompt)

        # Extract structured output
        if isinstance(result.final_output, AgentReport):
            return result.final_output.model_dump()
        else:
            # Fallback: try to parse as JSON
            return json.loads(str(result.final_output))
    except Exception as exc:
        error_msg = str(exc)
        if "connect" in error_msg.lower() or "refused" in error_msg.lower():
            raise RuntimeError(
                f"MCP Server unavailable at {os.getenv('MCP_SERVER_URL', 'http://127.0.0.1:8001/mcp')}. "
                "Please start the MCP Server first."
            ) from exc
        raise
