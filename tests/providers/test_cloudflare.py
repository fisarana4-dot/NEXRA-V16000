import pytest

from app.core.ai_fusion.providers.cloudflare import CloudflareWorkersAIProvider


def test_status_requires_account_and_token(monkeypatch):
    monkeypatch.delenv("CLOUDFLARE_ACCOUNT_ID", raising=False)
    monkeypatch.delenv("CLOUDFLARE_API_TOKEN", raising=False)
    provider = CloudflareWorkersAIProvider()
    assert provider.status()["status"] == "NOT_CONFIGURED"


def test_ask_requires_credentials(monkeypatch):
    monkeypatch.delenv("CLOUDFLARE_ACCOUNT_ID", raising=False)
    monkeypatch.delenv("CLOUDFLARE_API_TOKEN", raising=False)
    with pytest.raises(RuntimeError, match="CLOUDFLARE_ACCOUNT_ID"):
        CloudflareWorkersAIProvider().ask("hello")


def test_ask_parses_workers_ai_response(monkeypatch):
    monkeypatch.setenv("CLOUDFLARE_ACCOUNT_ID", "test-account")
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", "test-token")

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"success": True, "result": {"response": "Hello from Cloudflare"}}

    def fake_post(url, **kwargs):
        assert url.endswith("/ai/run/@cf/meta/llama-3.1-8b-instruct")
        assert kwargs["headers"]["Authorization"] == "Bearer test-token"
        assert kwargs["json"] == {"prompt": "hello"}
        return FakeResponse()

    monkeypatch.setattr("app.core.ai_fusion.providers.cloudflare.httpx.post", fake_post)
    assert CloudflareWorkersAIProvider().ask("hello") == "Hello from Cloudflare"
