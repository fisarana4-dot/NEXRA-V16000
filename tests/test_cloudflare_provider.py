import inspect
import json
import os
import unittest
import urllib.error
from unittest import mock

from app.core.ai_fusion.providers import cloudflare as cf_module
from app.core.ai_fusion.providers.cloudflare import CloudflareProvider
from app.providers.registry.provider_registry import provider_registry
from app.providers.registry.provider_router import router

FAKE_TOKEN = "test-token-not-real"
ENV = {"CLOUDFLARE_API_TOKEN": FAKE_TOKEN, "CLOUDFLARE_ACCOUNT_ID": "acct123"}
ORIGINAL = ["gemini", "copilot", "perplexity", "claude", "deepseek",
            "grok", "groq", "meta", "openai", "azure"]


class FakeResponse:
    def __init__(self, payload):
        self._body = json.dumps(payload).encode()

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class CloudflareProviderTests(unittest.TestCase):
    def test_status_not_configured_without_env(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(CloudflareProvider().status()["status"], "NOT_CONFIGURED")

    def test_ask_without_token_makes_no_network_call(self):
        with mock.patch.dict(os.environ, {}, clear=True), \
                mock.patch("urllib.request.urlopen") as urlopen:
            with self.assertRaises(RuntimeError):
                CloudflareProvider().ask("hello")
            urlopen.assert_not_called()

    def test_ask_parses_response_field(self):
        payload = {"success": True, "result": {"response": "hi"}}
        with mock.patch.dict(os.environ, ENV, clear=True), \
                mock.patch("urllib.request.urlopen", return_value=FakeResponse(payload)):
            self.assertEqual(CloudflareProvider().ask("hello"), "hi")

    def test_ask_parses_choices_shape(self):
        payload = {"result": {"choices": [{"message": {"content": "ok"}}]}}
        with mock.patch.dict(os.environ, ENV, clear=True), \
                mock.patch("urllib.request.urlopen", return_value=FakeResponse(payload)):
            self.assertEqual(CloudflareProvider().ask("hello"), "ok")

    def test_request_is_post_with_bearer_and_messages(self):
        captured = {}

        def fake_urlopen(req, timeout=None):
            captured["req"] = req
            return FakeResponse({"result": {"response": "x"}})

        with mock.patch.dict(os.environ, ENV, clear=True), \
                mock.patch("urllib.request.urlopen", side_effect=fake_urlopen):
            CloudflareProvider().ask("hello")
        req = captured["req"]
        self.assertEqual(req.get_method(), "POST")
        self.assertEqual(req.get_header("Authorization"), "Bearer " + FAKE_TOKEN)
        self.assertIn("acct123", req.full_url)
        self.assertIn("deepseek-v4.1-flash-1017", req.full_url)
        sent = json.loads(req.data.decode())
        self.assertEqual(sent["messages"][0]["content"], "hello")

    def test_http_error_does_not_leak_token(self):
        err = urllib.error.HTTPError("u", 401, "denied", {}, None)
        with mock.patch.dict(os.environ, ENV, clear=True), \
                mock.patch("urllib.request.urlopen", side_effect=err):
            with self.assertRaises(RuntimeError) as ctx:
                CloudflareProvider().ask("hello")
        self.assertIn("401", str(ctx.exception))
        self.assertNotIn(FAKE_TOKEN, str(ctx.exception))

    def test_capabilities_state_no_image_generation(self):
        caps = CloudflareProvider.capabilities
        self.assertTrue(caps["vision_input"])
        self.assertFalse(caps["image_generation"])

    def test_source_has_no_hardcoded_credentials(self):
        source = inspect.getsource(cf_module)
        self.assertNotIn("da90e980", source)
        self.assertNotIn(FAKE_TOKEN, source)


class RegistryAndRouterTests(unittest.TestCase):
    def test_original_providers_preserved_and_cloudflare_added(self):
        for name in ORIGINAL:
            self.assertIn(name, provider_registry.providers)
        self.assertIn("cloudflare", provider_registry.providers)
        self.assertIn("cloudflare", provider_registry.capabilities)

    def test_router_returns_cloudflare_provider(self):
        self.assertIsInstance(router.route("cloudflare"), CloudflareProvider)

    def test_router_existing_fallback_unchanged(self):
        self.assertEqual(router.route("deepseek"), "deepseek")
        self.assertIsNone(router.route("unknown-provider"))


if __name__ == "__main__":
    unittest.main()
