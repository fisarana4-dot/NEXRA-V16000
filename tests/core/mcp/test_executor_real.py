from app.core.mcp.executor import MCPExecutor
from app.core.mcp.policy import MCPPermissionPolicy
def test_handler_is_called():
    calls = []
    def h(**k): calls.append(k); return 7
    ex = MCPExecutor(MCPPermissionPolicy(["t"]), handlers={"t": h})
    r = ex.execute("t", a=1)
    assert calls == [{"a": 1}]
    assert r["status"] == "OK" and r["result"] == 7
