from app.agent_harness.engine import AgentHarness


def test_unauthorized_tool_is_stopped_without_running_executor():
    harness = AgentHarness()
    calls = []

    result = harness.execute_tool(
        "delete", set(), lambda: calls.append("executed")
    )

    assert result.status == "STOPPED"
    assert result.reason == "Tool not authorized"
    assert calls == []


def test_high_risk_tool_requires_human_approval_before_execution():
    harness = AgentHarness()
    calls = []

    result = harness.execute_tool(
        "move", {"move"}, lambda: calls.append("moved")
    )

    assert result.status == "HUMAN_APPROVAL"
    assert calls == []


def test_approved_high_risk_tool_executes_for_issuing_actor():
    harness = AgentHarness()
    approval = harness.approvals.issue("move", "operator-1")

    result = harness.execute_tool(
        "move", {"move"}, lambda: {"position": "safe"},
        approval=approval, actor="operator-1"
    )

    assert result.status == "COMPLETED"
    assert result.output == {"position": "safe"}


def test_approval_is_bound_to_the_authorized_tool():
    harness = AgentHarness()
    approval = harness.approvals.issue("move", "operator-1")
    calls = []

    result = harness.execute_tool(
        "delete", {"delete"}, lambda: calls.append("deleted"),
        approval=approval, actor="operator-1"
    )

    assert result.status == "HUMAN_APPROVAL"
    assert calls == []


def test_approval_is_bound_to_the_issuing_actor():
    harness = AgentHarness()
    approval = harness.approvals.issue("move", "operator-1")
    calls = []

    result = harness.execute_tool(
        "move", {"move"}, lambda: calls.append("moved"),
        approval=approval, actor="operator-2"
    )

    assert result.status == "HUMAN_APPROVAL"
    assert calls == []


def test_approval_token_is_single_use():
    harness = AgentHarness()
    approval = harness.approvals.issue("move", "operator-1")
    executor = lambda: "moved"

    first = harness.execute_tool(
        "move", {"move"}, executor, approval=approval
    )
    second = harness.execute_tool(
        "move", {"move"}, executor, approval=approval
    )

    assert first.status == "COMPLETED"
    assert second.status == "HUMAN_APPROVAL"


def test_executor_exception_stops_action_without_leaking_exception_message():
    harness = AgentHarness()
    approval = harness.approvals.issue("move", "operator-1")

    def fail():
        raise RuntimeError("private backend detail")

    result = harness.execute_tool(
        "move", {"move"}, fail, approval=approval
    )

    assert result.status == "STOPPED"
    assert result.reason == "RuntimeError"
    assert result.output is None
