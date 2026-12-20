# Cloudflare Workers AI (NEXRA provider)

Cloudflare Workers AI is an optional provider and is appended after the existing
providers in the AI fallback chain. Existing provider order and credentials remain
unchanged.

## Environment

Set these values in the runtime environment (never commit real credentials):

- `CLOUDFLARE_ACCOUNT_ID`: Cloudflare account ID.
- `CLOUDFLARE_API_TOKEN`: API token with Workers AI Read permission (Cloudflare's
  REST quick-start may offer a token with Workers AI Read and Edit).
- `CLOUDFLARE_AI_MODEL`: optional model ID; defaults to
  `@cf/meta/llama-3.1-8b-instruct`.
- `CLOUDFLARE_AI_TIMEOUT`: optional request timeout in seconds; defaults to 45.

The provider calls the account-scoped endpoint
`POST /accounts/{account_id}/ai/run/{model}` with a bearer token and a JSON prompt.

## Free-tier guardrails

Workers AI currently includes 10,000 Neurons per day on the Workers Free plan.
The free allocation resets daily at 00:00 UTC. Requests may fail after the
allocation is exhausted; NEXRA should then continue to report the provider error
and let its existing fallback policy handle the next request. Some catalog models
require a paid plan, so keep the default model configurable and verify model
eligibility in Cloudflare's current catalog before changing it.

Official docs:
- https://developers.cloudflare.com/workers-ai/get-started/rest-api/
- https://developers.cloudflare.com/workers-ai/platform/pricing/
- https://developers.cloudflare.com/workers-ai/models/
