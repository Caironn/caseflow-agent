import json
from types import SimpleNamespace

import pytest
from google.genai import types

from caseflow import (
    ModelResponseError,
    TOOL_DECLARATIONS,
    ToolExecutionError,
    execute_tool,
    format_provider_error,
    run_investigation,
)


def _final_response(report):
    return SimpleNamespace(
        function_calls=None,
        text=json.dumps(report),
    )


class FakeModel:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.contents = []

    def __call__(self, contents):
        self.contents.append(contents)
        return next(self.responses)


def _function_response(calls, *, thought_signature=None, parts=None):
    if parts is None:
        parts = [
            types.Part(
                function_call=types.FunctionCall(name=call.name, args=call.args),
                thought_signature=thought_signature,
            )
            for call in calls
        ]
    return SimpleNamespace(
        function_calls=calls,
        candidates=[SimpleNamespace(content=types.Content(role="model", parts=parts))],
        text=None,
    )


def test_read_only_tools_return_synthetic_evidence():
    case_details = execute_tool("get_case_details", {"case_id": "CF-1042"}, "CF-1042")
    transactions = execute_tool(
        "summarize_transactions", {"case_id": "CF-1042"}, "CF-1042"
    )
    policy = execute_tool("get_policy_note", {"case_id": "CF-1042"}, "CF-1042")

    assert case_details["evidence"][0]["id"] == "CASE-1042"
    assert [row["id"] for row in transactions["evidence"]] == [
        "TX-1042-A",
        "TX-1042-B",
    ]
    assert policy["evidence"][0]["id"] == "POLICY-DELIVERY"


def test_timeline_and_missing_evidence_tools_return_linked_synthetic_records():
    case_ids = ("CF-1042", "CF-2097", "CF-3186", "CF-4275")
    declared_tools = {declaration["name"] for declaration in TOOL_DECLARATIONS}
    assert {"get_case_timeline", "identify_missing_evidence"} <= declared_tools

    for case_id in case_ids:
        timeline = execute_tool("get_case_timeline", {"case_id": case_id}, case_id)
        timeline_evidence_ids = {item["id"] for item in timeline["evidence"]}
        assert [event["date"] for event in timeline["events"]] == sorted(
            event["date"] for event in timeline["events"]
        )
        assert {
            event["evidence_id"] for event in timeline["events"]
        } <= timeline_evidence_ids

        missing = execute_tool(
            "identify_missing_evidence", {"case_id": case_id}, case_id
        )
        supporting_evidence_ids = {item["id"] for item in missing["evidence"]}
        assert missing["gaps"]
        assert all(
            evidence_id in supporting_evidence_ids
            for gap in missing["gaps"]
            for evidence_id in gap["evidence_ids"]
        )


def test_missing_evidence_tool_supports_validated_findings():
    call = SimpleNamespace(
        name="identify_missing_evidence", args={"case_id": "CF-3186"}
    )
    report = {
        "findings": [
            {
                "text": "The refund is marked initiated, but no provider posting reference is present.",
                "evidence_ids": ["TX-3186-B"],
            }
        ],
        "follow_up_questions": ["Is a provider posting reference available?"],
    }
    model = FakeModel([_function_response([call]), _final_response(report)])

    result = run_investigation("CF-3186", "What evidence is missing?", model)

    assert result["report"]["findings"][0]["evidence_ids"] == ["TX-3186-B"]
    assert {item["id"] for item in result["evidence"]} == {"TX-3186-B"}


def test_tool_rejects_case_switching_and_malformed_arguments():
    with pytest.raises(ToolExecutionError, match="selected case"):
        execute_tool("get_case_details", {"case_id": "CF-2097"}, "CF-1042")
    with pytest.raises(ToolExecutionError, match="string case_id"):
        execute_tool("get_case_details", {"case_id": 1042}, "CF-1042")


def test_investigation_runs_tools_and_checks_evidence_citations():
    report = {
        "findings": [
            {
                "text": "The intake reports non-receipt, while a delivery scan is recorded.",
                "evidence_ids": ["CASE-1042", "TX-1042-B"],
            }
        ],
        "follow_up_questions": ["Can the carrier provide the delivery location?"],
    }
    case_details_call = SimpleNamespace(
        name="get_case_details", args={"case_id": "CF-1042"}
    )
    transactions_call = SimpleNamespace(
        name="summarize_transactions", args={"case_id": "CF-1042"}
    )
    model = FakeModel(
        [
            _function_response([case_details_call, transactions_call]),
            _final_response(report),
        ]
    )

    result = run_investigation("CF-1042", "What evidence is available?", model)

    assert [event["tool"] for event in result["tool_events"]] == [
        "get_case_details",
        "summarize_transactions",
    ]
    assert {item["id"] for item in result["evidence"]} == {
        "CASE-1042",
        "TX-1042-A",
        "TX-1042-B",
    }
    function_responses = model.contents[1][-2:]
    assert all(
        "function_response" in entry["parts"][0] for entry in function_responses
    )
    assert result["report"]["findings"] == report["findings"]


def test_function_call_replay_preserves_thought_signature():
    signature = b"opaque-response-signature"
    call = SimpleNamespace(name="get_case_details", args={"case_id": "CF-1042"})
    report = {
        "findings": [
            {"text": "The intake is recorded.", "evidence_ids": ["CASE-1042"]}
        ],
        "follow_up_questions": [],
    }
    model = FakeModel(
        [
            _function_response([call], thought_signature=signature),
            _final_response(report),
        ]
    )

    run_investigation("CF-1042", "", model)

    replayed_content = model.contents[1][1]
    assert "thoughtSignature" in replayed_content["parts"][0]
    assert (
        types.Content.model_validate(replayed_content)
        .parts[0]
        .thought_signature
        == signature
    )


def test_investigation_rejects_uncited_or_unknown_evidence():
    call = SimpleNamespace(name="get_case_details", args={"case_id": "CF-1042"})
    model = FakeModel(
        [
            _function_response(
                [call],
                parts=[
                    types.Part(
                        function_call=types.FunctionCall(
                            name="get_case_details", args={"case_id": "CF-1042"}
                        )
                    )
                ],
            ),
            _final_response(
                {
                    "findings": [
                        {"text": "Unsupported claim.", "evidence_ids": ["MADE-UP-ID"]}
                    ],
                    "follow_up_questions": [],
                }
            ),
        ]
    )

    with pytest.raises(ModelResponseError, match="not returned by the tools"):
        run_investigation("CF-1042", "", model)


def test_investigation_rejects_malformed_model_output_and_tool_calls():
    malformed_json = FakeModel([SimpleNamespace(function_calls=None, text="not JSON")])
    with pytest.raises(ModelResponseError, match="not valid JSON"):
        run_investigation("CF-1042", "", malformed_json)

    malformed_tool_call = FakeModel(
        [
            _function_response(
                [SimpleNamespace(name="get_case_details", args="not an object")],
                parts=[
                    types.Part(
                        function_call=types.FunctionCall(
                            name="get_case_details", args={"case_id": "CF-1042"}
                        )
                    )
                ],
            )
        ]
    )
    with pytest.raises(ToolExecutionError, match="must be an object"):
        run_investigation("CF-1042", "", malformed_tool_call)


def test_provider_errors_explain_api_failures_and_redact_keys():
    invalid_model = SimpleNamespace(
        code=404,
        status="NOT_FOUND",
        message="models/example-model is not found",
    )
    timeout = TimeoutError("request timed out")
    leaked_key = SimpleNamespace(
        code=403,
        status="PERMISSION_DENIED",
        message="invalid key AIza123456789012345678901234567890123",
    )

    assert "HTTP 404, not_found" in format_provider_error(invalid_model)
    assert "models/example-model is not found" in format_provider_error(invalid_model)
    assert "within 30 seconds" in format_provider_error(timeout)
    assert "AIza123456789012345678901234567890123" not in format_provider_error(leaked_key)
    assert "[redacted API key]" in format_provider_error(leaked_key)
