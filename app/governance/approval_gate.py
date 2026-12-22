"""Human approval validation for sensitive operations; deny by default."""
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional


@dataclass(frozen=True)
class Approval:
    approval_id: str
    requester_id: str
    approver_id: str
    action: str
    resource_id: str
    approved_at: datetime
    expires_at: datetime


def require_approval(
    approval: Optional[Approval], *, requester_id: str, action: str,
    resource_id: str, now: Optional[datetime] = None,
) -> bool:
    """Validate an exact, unexpired, independently approved action.

    Persistence, identity authentication, and replay prevention must be supplied
    by the calling approval service; this validator never treats a missing
    approval as consent.
    """
    if not isinstance(approval, Approval):
        raise PermissionError("Explicit human approval is required.")
    expected = (requester_id, action, resource_id)
    actual = (approval.requester_id, approval.action, approval.resource_id)
    if any(not isinstance(v, str) or not v.strip() for v in expected + actual):
        raise PermissionError("Approval identity and scope must be explicit.")
    if not approval.approval_id or not approval.approval_id.strip():
        raise PermissionError("Approval identifier is required.")
    if not approval.approver_id or not approval.approver_id.strip():
        raise PermissionError("Approver identity is required.")
    if approval.approver_id == requester_id:
        raise PermissionError("A requester cannot approve their own action.")
    if actual != expected:
        raise PermissionError("Approval does not match the requested action.")
    current = now or datetime.now(timezone.utc)
    timestamps = (approval.approved_at, approval.expires_at, current)
    if any(not isinstance(value, datetime) or value.tzinfo is None
           or value.utcoffset() is None for value in timestamps):
        raise PermissionError("Approval timestamps must be timezone-aware.")
    if approval.approved_at > current or approval.expires_at <= current:
        raise PermissionError("Approval is not currently valid.")
    if approval.expires_at <= approval.approved_at:
        raise PermissionError("Approval expiry must follow its approval time.")
    return True
