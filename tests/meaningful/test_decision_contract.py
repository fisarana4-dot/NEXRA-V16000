import pytest
from pydantic import ValidationError

from app.core.ai_fusion.contracts.decision import Decision


def test_decision_accepts_all_required_fields():
    decision = Decision(status="review", provider="local", answer="Needs human approval")
    assert decision.status == "review"
    assert decision.provider == "local"
    assert decision.answer == "Needs human approval"


@pytest.mark.parametrize("missing", ["status", "provider", "answer"])
def test_decision_rejects_missing_required_field(missing):
    payload = {
        "status": "review",
        "provider": "local",
        "answer": "Needs human approval",
    }
    del payload[missing]
    with pytest.raises(ValidationError):
        Decision(**payload)


def test_decision_rejects_non_string_required_values():
    with pytest.raises(ValidationError):
        Decision(status={"state": "review"}, provider="local", answer="response")
