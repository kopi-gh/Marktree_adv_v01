from __future__ import annotations

import json
import os
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


REPORT_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "executive_summary": {
            "type": "string",
            "description": "Brief overall diagnosis of the advertising report.",
        },
        "key_findings": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Important findings from the report.",
        },
        "negative_keyword_candidates": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "keyword": {"type": "string"},
                    "reason": {"type": "string"},
                    "suggested_action": {"type": "string"},
                },
                "required": ["keyword", "reason", "suggested_action"],
            },
        },
        "scaling_opportunities": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "keyword": {"type": "string"},
                    "reason": {"type": "string"},
                    "suggested_action": {"type": "string"},
                },
                "required": ["keyword", "reason", "suggested_action"],
            },
        },
        "bid_adjustment_suggestions": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "keyword": {"type": "string"},
                    "direction": {"type": "string", "enum": ["increase", "decrease", "hold"]},
                    "reason": {"type": "string"},
                },
                "required": ["keyword", "direction", "reason"],
            },
        },
        "listing_conversion_signals": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Potential listing-level issues suggested by ad performance.",
        },
        "next_7_day_action_plan": {
            "type": "array",
            "items": {"type": "string"},
        },
        "risks_and_assumptions": {
            "type": "array",
            "items": {"type": "string"},
        },
    },
    "required": [
        "executive_summary",
        "key_findings",
        "negative_keyword_candidates",
        "scaling_opportunities",
        "bid_adjustment_suggestions",
        "listing_conversion_signals",
        "next_7_day_action_plan",
        "risks_and_assumptions",
    ],
}


def reduce_analysis_for_llm(analysis: dict[str, Any]) -> dict[str, Any]:
    """
    Do not send the full raw report to the model.
    Only send summary and selected top rows.
    """
    return {
        "summary": analysis.get("summary", {}),
        "category_counts": analysis.get("category_counts", []),
        "top_winners": analysis.get("top_winners", [])[:10],
        "waste_terms": analysis.get("waste_terms", [])[:10],
        "high_acos_terms": analysis.get("high_acos_terms", [])[:10],
        "low_conversion_terms": analysis.get("low_conversion_terms", [])[:10],
        "low_ctr_terms": analysis.get("low_ctr_terms", [])[:10],
        "scaling_opportunities": analysis.get("scaling_opportunities", [])[:10],
    }


def generate_ai_report(analysis: dict[str, Any]) -> dict[str, Any]:
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is missing. Please add it to your .env file."
        )

    client = OpenAI(api_key=api_key)
    llm_input = reduce_analysis_for_llm(analysis)

    system_prompt = """
You are a senior Amazon PPC and marketplace operations consultant.
You analyze Amazon advertising search term reports.

Rules:
- Do not calculate metrics yourself if metrics are already provided.
- Use the provided summary and keyword groups.
- Be practical and action-oriented.
- Do not overclaim. Mention assumptions and data limitations.
- Return only valid JSON matching the provided schema.
"""

    user_prompt = f"""
Analyze this Amazon Ads report summary and generate a practical PPC optimization report.

Input data:
{json.dumps(llm_input, ensure_ascii=False, indent=2)}
"""

    response = client.responses.create(
        model=model,
        store=False,
        input=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        text={
            "format": {
                "type": "json_schema",
                "name": "amazon_ads_ai_report",
                "schema": REPORT_SCHEMA,
                "strict": True,
            }
        },
    )

    return json.loads(response.output_text)