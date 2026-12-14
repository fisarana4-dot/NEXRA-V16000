class MCPExecutor:
    def __init__(self, policy, handlers=None): self.policy = policy; self.handlers = handlers or {}
    def check(self, name): return self.policy.allows(name)
    def execute(self, name, **kwargs):
        if not self.check(name): return {"status": "DENIED"}
        if name in self.handlers: return {"status": "OK", "tool": name, "result": self.handlers[name](**kwargs)}
        return {"status": "READY", "tool": name, "args": kwargs}
