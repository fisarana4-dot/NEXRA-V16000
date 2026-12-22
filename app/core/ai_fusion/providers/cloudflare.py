import json
import os
import urllib.error
import urllib.request

from .base.base_provider import BaseProvider

DEFAULT_MODEL = "@cf/deepseek-ai/deepseek-v4.1-flash-1017"


class CloudflareProvider(BaseProvider):
    """Optional Cloudflare Workers AI provider (text in, text out).

    Reads CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID from the
    environment. Nothing secret is stored in code or returned in errors.
    The model can read images but cannot generate them.
    """

    name = "cloudflare"
    capabilities = {"text": True, "vision_input": True, "image_generation": False}

    def _token(self):
        return os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()

    def _account(self):
        return os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()

    def _model(self):
        return os.environ.get("CLOUDFLARE_MODEL", DEFAULT_MODEL).strip()

    def _url(self):
        return "https://api.cloudflare.com/client/v4/accounts/%s/ai/run/%s" % (
            self._account(),
            self._model(),
        )

    def status(self):
        if not (self._token() and self._account()):
            return {"provider": self.name, "status": "NOT_CONFIGURED"}
        return {"provider": self.name, "status": "CONFIGURED"}

    def ask(self, text, timeout=60):
        token = self._token()
        if not (token and self._account()):
            raise RuntimeError("Cloudflare provider is not configured")
        body = json.dumps({"messages": [{"role": "user", "content": text}]}).encode()
        req = urllib.request.Request(
            self._url(),
            data=body,
            method="POST",
            headers={
                "Authorization": "Bearer " + token,
                "Content-Type": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            raise RuntimeError("Cloudflare request failed: HTTP %s" % e.code) from None
        except urllib.error.URLError:
            raise RuntimeError("Cloudflare request failed: network error") from None
        return self._extract(data)

    @staticmethod
    def _extract(data):
        if not data.get("success", True):
            raise RuntimeError("Cloudflare API reported failure")
        result = data.get("result", data)
        if isinstance(result, dict):
            if isinstance(result.get("response"), str):
                return result["response"]
            choices = result.get("choices")
            if choices:
                content = choices[0].get("message", {}).get("content")
                if isinstance(content, str):
                    return content
        raise RuntimeError("Unexpected Cloudflare response format")
