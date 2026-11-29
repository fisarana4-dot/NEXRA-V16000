import json
import pytest
from app.core.mcp.policy import MCPPermissionPolicy
from app.core.mcp.executor import MCPExecutor
from app.agent_harness.engine import AgentHarness
from app.rag.service import retrieve_context
from app.intelligence.brain import NexraBrain
def test_mcp_denies_unapproved_tool():
    e=MCPExecutor(MCPPermissionPolicy([]))
    assert e.execute("delete_files")["status"]=="DENIED"
def test_mcp_allows_approved_tool():
    e=MCPExecutor(MCPPermissionPolicy(["gmail.search"]))
    r=e.execute("gmail.search",q="NEXRA")
    assert r["status"]=="READY" and r["tool"]=="gmail.search"
def test_harness_blocks_unauthorized_tool():
    h=AgentHarness()
    r=h.execute_tool("delete_files",set(),lambda:"no")
    assert r.status=="STOPPED" and r.reason=="Tool not authorized"
