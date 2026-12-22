"""Fail-closed, dependency-free Zero Trust authorization primitives.

Call authorize() at each protected operation boundary. This module deliberately
uses exact permission and tenant matches; it does not grant wildcard access.
"""
from dataclasses import dataclass
from typing import FrozenSet


@dataclass(frozen=True)
class AccessContext:
    subject_id: str
    tenant_id: str
    action: str
    resource_tenant_id: str
    authenticated: bool
    permissions: FrozenSet[str]
    mfa_verified: bool = False


def authorize(context: AccessContext, *, require_mfa: bool = False) -> bool:
    """Return True only when identity, tenant, action, and required MFA match."""
    if not isinstance(context, AccessContext):
        raise PermissionError("A valid access context is required.")
    required = (context.subject_id, context.tenant_id, context.action,
                context.resource_tenant_id)
    if any(not isinstance(value, str) or not value.strip() for value in required):
        raise PermissionError("Identity, tenant, action, and resource are required.")
    if context.authenticated is not True:
        raise PermissionError("Authentication is required.")
    if context.tenant_id != context.resource_tenant_id:
        raise PermissionError("Cross-tenant access is denied.")
    if not isinstance(context.permissions, (set, frozenset)):
        raise PermissionError("Explicit permissions are required.")
    if context.action not in context.permissions:
        raise PermissionError("The requested action is not permitted.")
    if require_mfa and context.mfa_verified is not True:
        raise PermissionError("Multi-factor authentication is required.")
    return True
