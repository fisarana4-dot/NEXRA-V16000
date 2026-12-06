import pytest

from app.core.mcp.policy import MCPPermissionPolicy


def test_policy_allows_an_explicitly_listed_tool():
    policy = MCPPermissionPolicy(["buyer.lookup", "evidence.read"])
    assert policy.allows("buyer.lookup") is True


def test_policy_denies_a_tool_not_in_allowlist():
    policy = MCPPermissionPolicy(["evidence.read"])
    assert policy.allows("buyer.delete") is False


def test_policy_denies_every_tool_by_default():
    policy = MCPPermissionPolicy()
    assert policy.allows("buyer.lookup") is False


def test_policy_deduplicates_allowlist_entries():
    policy = MCPPermissionPolicy(["evidence.read", "evidence.read"])
    assert policy.allows("evidence.read") is True


@pytest.mark.parametrize("name", ["", "unknown", "admin.override"])
def test_policy_does_not_grant_unlisted_names(name):
    policy = MCPPermissionPolicy(["evidence.read"])
    assert policy.allows(name) is False
