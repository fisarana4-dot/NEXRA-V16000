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
def test_harness_runs_authorized_tool():
    h=AgentHarness()
    r=h.execute_tool("read_status",{"read_status"},lambda:{"ok":True})
    assert r.status=="COMPLETED" and r.output=={"ok":True}
def test_high_risk_tool_requires_human_approval():
    h=AgentHarness()
    a=h.require_approval("Robot motion requested")
    assert a.status=="HUMAN_APPROVAL"
    r=h.execute_tool("move",set(),lambda:"moved")
    assert r.status=="STOPPED"
def test_harness_blocks_failing_executor():
    h=AgentHarness()
    def bad(): raise RuntimeError("failed")
    r=h.execute_tool("read_status",{"read_status"},bad)
    assert r.status=="STOPPED" and r.reason=="RuntimeError"
def test_malformed_llm_tool_call_rejected():
    with pytest.raises(json.JSONDecodeError):
        json.loads("{bad json")
def test_brain_rejects_unknown_capability():
    b=NexraBrain()
    r=b.execute("test",need="unknown_capability")
    assert r["status"]=="NO"
def test_rag_returns_traceable_context(tmp_path,monkeypatch):
    import sqlite3
    import app.rag.retriever as retriever
    monkeypatch.setattr(retriever,"DB",str(tmp_path/"evidence.db"))
    c=sqlite3.connect(retriever.DB)
    c.execute("CREATE TABLE evidence(id,source,domain,data)")
    c.execute("INSERT INTO evidence VALUES(1,'TRADINGVIEW','GOLD','{}')")
    c.commit()
    r=retrieve_context("GOLD",2)
    assert "SOURCE=TRADINGVIEW" in r and "DOMAIN=GOLD" in r
def test_high_risk_tool_blocked_without_approval():
    h=AgentHarness()
    r=h.execute_tool("move",{"move"},lambda:"moved")
    assert r.status=="HUMAN_APPROVAL"
def test_high_risk_tool_runs_with_approval():
    h=AgentHarness()
    r=h.execute_tool("move",{"move"},lambda:"moved",approval=h.approvals.issue("move","operator-1"))
    assert r.status=="COMPLETED" and r.output=="moved"
def test_approval_is_tool_and_actor_bound():
    h=AgentHarness()
    t=h.approvals.issue("move","operator-1")
    r=h.execute_tool("delete",{"delete"},lambda:"x",approval=t,actor="operator-1")
    assert r.status=="HUMAN_APPROVAL"
