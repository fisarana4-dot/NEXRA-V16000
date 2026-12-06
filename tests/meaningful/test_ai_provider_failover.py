from app.core.ai_fusion.health.failover import run


def test_failover_returns_first_successful_provider():
    provider, result = run(["primary", "backup"], lambda name: f"ok:{name}")
    assert (provider, result) == ("primary", "ok:primary")


def test_failover_skips_provider_that_raises():
    def call(provider):
        if provider == "primary":
            raise RuntimeError("provider unavailable")
        return "response"

    assert run(["primary", "backup"], call) == ("backup", "response")


def test_failover_continues_after_multiple_provider_errors():
    attempted = []

    def call(provider):
        attempted.append(provider)
        if provider != "third":
            raise TimeoutError(provider)
        return "recovered"

    assert run(["first", "second", "third"], call) == ("third", "recovered")
    assert attempted == ["first", "second", "third"]


def test_failover_returns_explicit_sentinel_when_all_providers_fail():
    def call(provider):
        raise ConnectionError(provider)

    assert run(["one", "two"], call) == (None, "NO_PROVIDER_AVAILABLE")


def test_failover_with_empty_chain_returns_no_provider_sentinel():
    assert run([], lambda provider: "unused") == (None, "NO_PROVIDER_AVAILABLE")
