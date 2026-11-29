from app.agent_harness.tokens import Store
from dataclasses import dataclass
from typing import Any

@dataclass
class HarnessResult:
    status: str
    output: Any = None
    reason: str = ""

HIGH_RISK_TOOLS = {"move","lift","cut","deploy","delete","disable_emergency_stop"}

class AgentHarness:
    def __init__(self, max_retries: int = 2, approvals=None):
        if max_retries < 0:
            raise ValueError("Invalid retry limit")
        self.max_retries = max_retries
        self.approvals = approvals or Store()

    def stop(self, reason: str) -> HarnessResult:
        return HarnessResult("STOPPED", reason=reason)

    def require_approval(self, reason: str) -> HarnessResult:
        return HarnessResult("HUMAN_APPROVAL", reason=reason)

    def authorize_tool(self, tool: str, allowed: set) -> bool:
        return isinstance(tool, str) and bool(tool.strip()) and isinstance(allowed, (set, frozenset)) and tool in allowed

    def execute_tool(self, tool: str, allowed: set, executor: Any, approval=None, actor="operator-1") -> HarnessResult:
        if not self.authorize_tool(tool, allowed):
            return self.stop("Tool not authorized")
        if tool in HIGH_RISK_TOOLS and not self.approvals.use(approval,tool,actor):
            return self.require_approval("High-risk tool requires approval")
        if not callable(executor):
            return self.stop("Invalid executor")
        try:
            result = executor()
        except Exception as exc:
            return self.stop(type(exc).__name__)
        return HarnessResult("COMPLETED", output=result)
