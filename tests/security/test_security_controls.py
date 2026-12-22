from datetime import datetime, timedelta, timezone

import pytest

from app.governance.approval_gate import Approval, require_approval
from app.security.zero_trust import AccessContext, authorize
from app.core.security.integrity import chain_hash, verify_chain


def context(**overrides):
    values = dict(subject_id="u1", tenant_id="t1", action="read",
                  resource_tenant_id="t1", authenticated=True,
                  permissions=frozenset({"read"}))
    values.update(overrides)
    return AccessContext(**values)


def test_zero_trust_allows_exact_authenticated_tenant_permission():
    assert authorize(context()) is True


@pytest.mark.parametrize("changes", [
    {"authenticated": False},
    {"tenant_id": "tenant-a", "resource_tenant_id": "tenant-b"},
    {"permissions": frozenset()},
    {"action": ""},
    {"subject_id": ""},
])
def test_zero_trust_denies_missing_or_mismatched_context(changes):
    with pytest.raises(PermissionError):
        authorize(context(**changes))


def test_zero_trust_requires_mfa_when_policy_demands_it():
    with pytest.raises(PermissionError, match="Multi-factor"):
        authorize(context(), require_mfa=True)
    assert authorize(context(mfa_verified=True), require_mfa=True)


def approval(**changes):
    now = datetime.now(timezone.utc)
    values = dict(approval_id="ap-1", requester_id="u1", approver_id="u2",
                  action="deploy", resource_id="service-a",
                  approved_at=now - timedelta(minutes=1),
                  expires_at=now + timedelta(minutes=5))
    values.update(changes)
    return Approval(**values)


def test_approval_gate_accepts_exact_unexpired_independent_approval():
    assert require_approval(approval(), requester_id="u1",
                            action="deploy", resource_id="service-a")


@pytest.mark.parametrize("changes", [
    {"approver_id": "u1"},
    {"action": "delete"},
    {"resource_id": "service-b"},
    {"expires_at": datetime(2000, 1, 1, tzinfo=timezone.utc)},
    {"approval_id": ""},
])
def test_approval_gate_rejects_invalid_scope_or_approval(changes):
    with pytest.raises(PermissionError):
        require_approval(approval(**changes), requester_id="u1",
                         action="deploy", resource_id="service-a")


def test_approval_gate_denies_missing_approval():
    with pytest.raises(PermissionError):
        require_approval(None, requester_id="u1", action="deploy",
                         resource_id="service-a")


def test_integrity_chain_detects_tampering_and_malformed_records():
    first = {"payload": {"event": "created"}, "hash": ""}
    first["hash"] = chain_hash(first["payload"])
    second = {"payload": {"event": "updated"}, "hash": ""}
    second["hash"] = chain_hash(second["payload"], first["hash"])
    assert verify_chain([first, second])
    assert not verify_chain([{**first, "payload": {"event": "forged"}}])
    assert not verify_chain([{"payload": {}, "hash": "not-a-hash"}])
    assert not verify_chain([{"payload": {}}])
    assert not verify_chain("not-a-sequence")


def test_integrity_chain_rejects_noncanonical_json_values():
    with pytest.raises(ValueError):
        chain_hash({"not_finite": float("nan")})

def test_approval_gate_rejects_non_string_approver_and_naive_timestamps():
    with pytest.raises(PermissionError):
        require_approval(approval(approver_id=123), requester_id="u1",
                         action="deploy", resource_id="service-a")
    with pytest.raises(PermissionError):
        require_approval(
            approval(approved_at=datetime(2026, 1, 1)),
            requester_id="u1", action="deploy", resource_id="service-a",
        )
