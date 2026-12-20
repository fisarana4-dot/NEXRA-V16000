import os

import httpx

from app.core.ai_fusion.providers.base.base_provider import BaseProvider


class CloudflareWorkersAIProvider(BaseProvider):
    """Cloudflare Workers AI provider using the account-scoped REST API."""

    name = "cloudflare"
    default_model = "@cf/meta/llama-3.1-8b-instruct"

    def __init__(self):
        self.account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
        self.api_token = os.getenv("CLOUDFLARE_API_TOKEN")
        self.model = os.getenv("CLOUDFLARE_AI_MODEL", self.default_model)
        self.timeout = float(os.getenv("CLOUDFLARE_AI_TIMEOUT", "45"))

    def status(self):
        configured = bool(self.account_id and self.api_token)
        return {
            "provider": self.name,
            "status": "CONFIGURED" if configured else "NOT_CONFIGURED",
            "model": self.model,
        }

    def ask(self, text):
        if not self.account_id or not self.api_token:
            raise RuntimeError(
                "CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN are required"
            )

        url = (
            "https://api.cloudflare.com/client/v4/accounts/"
            f"{self.account_id}/ai/run/{self.model}"
        )
        response = httpx.post(
            url,
            headers={
                "Authorization": f"Bearer {self.api_token}",
                "Content-Type": "application/json",
            },
            json={"prompt": text},
            timeout=self.timeout,
        )
        response.raise_for_status()
        payload = response.json()

        if not payload.get("success", False):
            raise RuntimeError("Cloudflare Workers AI request was not successful")

        result = payload.get("result") or {}
        answer = result.get("response")
        if not isinstance(answer, str) or not answer.strip():
            raise RuntimeError("Cloudflare Workers AI returned no text response")
        return answer
