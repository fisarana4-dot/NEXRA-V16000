from app.core.workflow.workflow_engine import WorkflowEngine


def test_define_returns_workflow_name():
    engine = WorkflowEngine()
    assert engine.define("enrich", []) == "enrich"


def test_run_applies_steps_in_declared_order():
    engine = WorkflowEngine()
    engine.define(
        "pipeline",
        [
            lambda data: {**data, "events": data["events"] + ["captured"]},
            lambda data: {**data, "events": data["events"] + ["validated"]},
        ],
    )
    assert engine.run("pipeline", {"events": []}) == {
        "events": ["captured", "validated"]
    }


def test_run_passes_step_output_to_the_next_step():
    engine = WorkflowEngine()
    engine.define("sum", [lambda data: {"value": data["value"] + 2},
                          lambda data: {"value": data["value"] * 3}])
    assert engine.run("sum", {"value": 4}) == {"value": 18}


def test_unknown_workflow_returns_supplied_context_unchanged():
    engine = WorkflowEngine()
    context = {"buyer_id": "B-17"}
    result = engine.run("not-defined", context)
    assert result == {"buyer_id": "B-17"}
    assert result is context


def test_empty_workflow_returns_empty_context():
    engine = WorkflowEngine()
    engine.define("empty", [])
    assert engine.run("empty") == {}
