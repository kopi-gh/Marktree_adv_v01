from __future__ import annotations

import json
import logging

from mcp.server.fastmcp import FastMCP

from app.rag_service import build_or_load_index, search_knowledge


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

mcp = FastMCP(
    name="amazon-ppc-knowledge",
    instructions="MCP server providing Amazon PPC knowledge search via Chroma vector database.",
    host="127.0.0.1",
    port=8001,
    streamable_http_path="/mcp",
)


@mcp.tool()
def search_ads_knowledge(query: str, top_k: int = 3) -> str:
    """Search the Amazon PPC knowledge base for relevant best practices and rules.

    Args:
        query: The search query describing what PPC knowledge is needed.
        top_k: Number of results to return (default 3).

    Returns:
        JSON string containing retrieved knowledge chunks with source metadata.
    """
    if not query or not query.strip():
        return json.dumps({"error": "Query must not be empty."})

    try:
        results = search_knowledge(query, top_k=top_k)
        return json.dumps(results, ensure_ascii=False, indent=2)
    except Exception as exc:
        return json.dumps({"error": f"Knowledge base unavailable: {str(exc)}"})


def main():
    """Start the MCP server with Streamable HTTP transport."""
    logger.info("Building or loading Chroma index...")
    try:
        chunk_count = build_or_load_index()
        logger.info(f"Knowledge index ready. Total chunks: {chunk_count}")
    except Exception as exc:
        logger.error(f"Failed to build knowledge index: {exc}")
        logger.info("Server will start but knowledge search may fail until index is built.")

    logger.info("Starting MCP Server on http://127.0.0.1:8001/mcp")
    mcp.run(transport="streamable-http")


if __name__ == "__main__":
    main()
