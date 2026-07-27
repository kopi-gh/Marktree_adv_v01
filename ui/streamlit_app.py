from __future__ import annotations

import json

import pandas as pd
import requests
import streamlit as st


DEFAULT_BACKEND_URL = "http://127.0.0.1:8000"


st.set_page_config(
    page_title="Amazon Ads Search Term Analyzer",
    page_icon="📊",
    layout="wide",
)


st.title("Amazon Ads Search Term Analyzer")
st.caption(
    "Upload an Amazon Ads report. The app calculates PPC metrics, classifies keywords, "
    "and generates an AI optimization report."
)


with st.sidebar:
    st.header("Settings")
    backend_url = st.text_input("FastAPI Backend URL", value=DEFAULT_BACKEND_URL)
    st.markdown("---")
    st.write("Local mode:")
    st.code("FastAPI: localhost:8000\nStreamlit: localhost:8501")


uploaded_file = st.file_uploader(
    "Upload Amazon Ads report",
    type=["csv", "xlsx", "xls"],
)


def post_file_to_backend(file) -> dict:
    files = {
        "file": (
            file.name,
            file.getvalue(),
            file.type or "application/octet-stream",
        )
    }
    response = requests.post(f"{backend_url}/analyze", files=files, timeout=120)

    if response.status_code != 200:
        raise RuntimeError(response.text)

    return response.json()


def post_report_request(analysis: dict) -> dict:
    response = requests.post(
        f"{backend_url}/generate-report",
        json=analysis,
        timeout=180,
    )

    if response.status_code != 200:
        raise RuntimeError(response.text)

    return response.json()["ai_report"]


def format_money(value):
    if value is None:
        return "N/A"
    return f"${value:,.2f}"


def format_pct(value):
    if value is None:
        return "N/A"
    return f"{value:.2%}"


def format_num(value):
    if value is None:
        return "N/A"
    return f"{value:,}"


if uploaded_file is not None:
    st.success(f"File uploaded: {uploaded_file.name}")

    if st.button("Analyze Report", type="primary"):
        with st.spinner("Analyzing report with pandas and rule-based logic..."):
            try:
                analysis = post_file_to_backend(uploaded_file)
                st.session_state["analysis"] = analysis
                st.success("Analysis completed.")
            except Exception as exc:
                st.error(f"Analysis failed: {exc}")


analysis = st.session_state.get("analysis")

if analysis:
    summary = analysis["summary"]

    st.subheader("Performance Overview")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Spend", format_money(summary["total_spend"]))
    col2.metric("Total Sales", format_money(summary["total_sales"]))
    col3.metric("Overall ACoS", format_pct(summary["overall_acos"]))
    col4.metric("Overall ROAS", f"{summary['overall_roas']:.2f}" if summary["overall_roas"] else "N/A")

    col5, col6, col7, col8 = st.columns(4)
    col5.metric("Clicks", format_num(summary["total_clicks"]))
    col6.metric("Impressions", format_num(summary["total_impressions"]))
    col7.metric("CTR", format_pct(summary["overall_ctr"]))
    col8.metric("CVR", format_pct(summary["overall_cvr"]))

    st.subheader("Keyword Category Counts")
    category_df = pd.DataFrame(analysis["category_counts"])
    st.dataframe(category_df, use_container_width=True)

    st.subheader("Keyword Preview")
    preview_df = pd.DataFrame(analysis["preview_rows"])
    st.dataframe(preview_df, use_container_width=True)

    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        [
            "Winners",
            "Waste Terms",
            "High ACoS",
            "Low Conversion",
            "Scaling Opportunities",
        ]
    )

    with tab1:
        st.dataframe(pd.DataFrame(analysis["top_winners"]), use_container_width=True)

    with tab2:
        st.dataframe(pd.DataFrame(analysis["waste_terms"]), use_container_width=True)

    with tab3:
        st.dataframe(pd.DataFrame(analysis["high_acos_terms"]), use_container_width=True)

    with tab4:
        st.dataframe(pd.DataFrame(analysis["low_conversion_terms"]), use_container_width=True)

    with tab5:
        st.dataframe(pd.DataFrame(analysis["scaling_opportunities"]), use_container_width=True)

    st.subheader("AI Optimization Report")

    if st.button("Generate AI Report with OpenAI"):
        with st.spinner("Calling OpenAI API and generating structured report..."):
            try:
                ai_report = post_report_request(analysis)
                st.session_state["ai_report"] = ai_report
                st.success("AI report generated.")
            except Exception as exc:
                st.error(f"AI report generation failed: {exc}")

    ai_report = st.session_state.get("ai_report")

    if ai_report:
        st.markdown("### Executive Summary")
        st.write(ai_report["executive_summary"])

        st.markdown("### Key Findings")
        for item in ai_report["key_findings"]:
            st.write(f"- {item}")

        st.markdown("### Negative Keyword Candidates")
        st.dataframe(
            pd.DataFrame(ai_report["negative_keyword_candidates"]),
            use_container_width=True,
        )

        st.markdown("### Scaling Opportunities")
        st.dataframe(
            pd.DataFrame(ai_report["scaling_opportunities"]),
            use_container_width=True,
        )

        st.markdown("### Bid Adjustment Suggestions")
        st.dataframe(
            pd.DataFrame(ai_report["bid_adjustment_suggestions"]),
            use_container_width=True,
        )

        st.markdown("### Listing / Conversion Signals")
        for item in ai_report["listing_conversion_signals"]:
            st.write(f"- {item}")

        st.markdown("### Next 7-Day Action Plan")
        for item in ai_report["next_7_day_action_plan"]:
            st.write(f"- {item}")

        st.markdown("### Risks and Assumptions")
        for item in ai_report["risks_and_assumptions"]:
            st.write(f"- {item}")

        st.download_button(
            label="Download AI Report JSON",
            data=json.dumps(ai_report, ensure_ascii=False, indent=2),
            file_name="ai_report.json",
            mime="application/json",
        )

    st.subheader("Export Analyzed Keywords")

    all_rows_df = pd.DataFrame(analysis["all_rows"])
    csv_data = all_rows_df.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        label="Download Analyzed Keywords CSV",
        data=csv_data,
        file_name="analyzed_keywords.csv",
        mime="text/csv",
    )

    st.subheader("PPC Advisor Agent (RAG + MCP)")

    if st.button("Run PPC Advisor Agent"):
        with st.spinner("Agent is analyzing with RAG knowledge search via MCP..."):
            try:
                response = requests.post(
                    f"{backend_url}/generate-agent-report",
                    json=analysis,
                    timeout=300,
                )
                if response.status_code != 200:
                    raise RuntimeError(response.json().get("detail", response.text))
                agent_report = response.json()["agent_report"]
                st.session_state["agent_report"] = agent_report
                st.success("Agent report generated.")
            except Exception as exc:
                st.error(f"Agent report failed: {exc}")

    agent_report = st.session_state.get("agent_report")

    if agent_report:
        st.markdown("### Agent Summary")
        st.write(agent_report.get("executive_summary", ""))

        st.markdown("### Recommendations")
        recs = agent_report.get("recommendations", [])
        if recs:
            rec_df = pd.DataFrame(recs)
            st.dataframe(rec_df, use_container_width=True)
        else:
            st.info("No recommendations generated.")

        st.markdown("### Knowledge Sources")
        sources = set()
        for rec in recs:
            for src in rec.get("knowledge_sources", []):
                sources.add(src)
        if sources:
            for src in sorted(sources):
                st.write(f"- {src}")
        else:
            st.info("No knowledge sources referenced.")

        st.markdown("### Limitations")
        for item in agent_report.get("limitations", []):
            st.write(f"- {item}")

        st.markdown("### Risks")
        for item in agent_report.get("risks", []):
            st.write(f"- {item}")

        st.markdown("### Technical Status")
        st.code(
            "Skill: amazon-ppc-analysis\n"
            "Agent: Amazon PPC Advisor Agent\n"
            "RAG: Enabled\n"
            "Vector DB: Chroma\n"
            "MCP Tool: search_ads_knowledge\n"
            "Execution Mode: Recommendation Only"
        )

        st.download_button(
            label="Download Agent Report JSON",
            data=json.dumps(agent_report, ensure_ascii=False, indent=2),
            file_name="agent_report.json",
            mime="application/json",
        )
else:
    st.info("Upload a CSV/XLSX advertising report and click Analyze Report.")