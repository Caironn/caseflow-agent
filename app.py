"""Streamlit interface for the human-reviewed Caseflow demo."""

from __future__ import annotations

import json
import os
from typing import Any

import streamlit as st
from dotenv import load_dotenv

from case_data import CASES
from caseflow import (
    CaseflowError,
    GEMINI_TOOLS,
    MODEL_NAME,
    SYSTEM_INSTRUCTION,
    run_investigation,
)


load_dotenv()


def _friendly_error(error: Exception) -> str:
    if isinstance(error, CaseflowError):
        return str(error)
    status_code = getattr(error, "status_code", None)
    message = str(error).lower()
    if status_code == 429 or any(
        marker in message
        for marker in ("resource_exhausted", "rate limit", "quota", "429")
    ):
        return (
            "Gemini's free-tier quota or rate limit was reached. Wait and try again, "
            "or check the current quota for your Google AI Studio project."
        )
    if status_code in (401, 403) or any(
        marker in message for marker in ("api key", "permission denied", "unauthenticated")
    ):
        return (
            "Gemini did not accept the API credentials. Check GEMINI_API_KEY in your "
            "local .env file and confirm the key is enabled in Google AI Studio."
        )
    return (
        "The Gemini request could not be completed. Check your connection and API "
        "configuration, then try again."
    )


def _render_json(value: Any) -> None:
    st.code(json.dumps(value, indent=2, ensure_ascii=False), language="json")


st.set_page_config(
    page_title="Caseflow | Agentic case review",
    page_icon="🔎",
    layout="wide",
)

st.title("Caseflow")
st.caption("A human-reviewed, evidence-first case investigation demo")
st.warning(
    "Synthetic data only. Gemini drafts observations and questions; it does not "
    "decide a case or take action. Review every draft and its cited evidence."
)

case_ids = list(CASES)
with st.sidebar:
    st.header("Investigation")
    selected_case_id = st.selectbox("Synthetic case", case_ids)
    case = CASES[selected_case_id]["case"]
    st.markdown(f"**Category:** {case['category']}")
    st.markdown(f"**Status:** {case['status']}")
    reviewer_question = st.text_area(
        "What should the assistant examine?",
        placeholder="For example: What information is present, and what is still missing?",
        max_chars=500,
    )
    run_clicked = st.button("Review evidence", type="primary", use_container_width=True)
    st.caption(f"Model: `{MODEL_NAME}`")

st.subheader(f"{selected_case_id} · {case['category']}")
st.write(case["reported_issue"])
st.caption(
    f"Fictional record for {case['customer_label']} · Opened {case['opened']}"
)

if run_clicked:
    st.session_state.pop("investigation", None)
    st.session_state.pop("investigation_error", None)
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        st.error(
            "GEMINI_API_KEY is missing. Add your Google AI Studio key to a local "
            ".env file (see .env.example), then restart the app."
        )
    else:
        try:
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=api_key)

            def generate_content(contents: list[dict[str, Any]]) -> Any:
                return client.models.generate_content(
                    model=MODEL_NAME,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                        tools=GEMINI_TOOLS,
                        temperature=0.2,
                    ),
                )

            with st.spinner("Gemini is reviewing the fictional records..."):
                st.session_state["investigation"] = run_investigation(
                    selected_case_id,
                    reviewer_question,
                    generate_content,
                )
            st.session_state.pop("investigation_error", None)
        except Exception as error:
            st.session_state.pop("investigation", None)
            st.session_state["investigation_error"] = _friendly_error(error)

if "investigation_error" in st.session_state:
    st.error(st.session_state["investigation_error"])

investigation = st.session_state.get("investigation")
if investigation and investigation["case_id"] == selected_case_id:
    report = investigation["report"]
    st.divider()
    st.subheader("Draft findings")
    for finding in report["findings"]:
        st.markdown(f"- {finding['text']}")
        cited = ", ".join(f"`{evidence_id}`" for evidence_id in finding["evidence_ids"])
        st.caption(f"Evidence: {cited}")

    st.subheader("Questions for a human reviewer")
    for question in report["follow_up_questions"]:
        st.markdown(f"- {question}")

    with st.expander(f"Supporting evidence ({len(investigation['evidence'])})"):
        for item in investigation["evidence"]:
            st.markdown(f"**{item['id']} · {item['source']}**")
            st.write(item["details"])

    with st.expander(f"Gemini tool activity ({len(investigation['tool_events'])})"):
        for index, event in enumerate(investigation["tool_events"], start=1):
            st.markdown(f"**{index}. `{event['tool']}`**")
            _render_json({"arguments": event["arguments"], "result": event["result"]})
elif not run_clicked:
    st.info("Choose a synthetic case and run an evidence review to see a draft.")
