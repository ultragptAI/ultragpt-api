# Errors

Errors use the OpenAI shape, so OpenAI SDKs raise their usual typed exceptions:

```json
{ "error": { "message": "…", "type": "invalid_request_error", "code": null, "param": "messages" } }
```

On `/v1/messages` errors use the Anthropic shape instead:

```json
{ "type": "error", "error": { "type": "invalid_request_error", "message": "…" } }
```

## Status codes

| Status | Type / code | Meaning | What to do |
| --- | --- | --- | --- |
| 400 | `invalid_request_error` | Malformed request; `param` names the field. `unsupported_parameter`: the model lacks tools or image input. | Fix the request. |
| 400 | `no_endpoints_match` | `provider.max_price` / `only` / `ignore` ruled out every endpoint of the model. | Relax the routing constraints. |
| 401 | `authentication_error` | Missing, invalid, revoked or expired key. | Check the key and header. |
| 402 | `insufficient_quota` | Balance too low for this request. | Top up, or lower `max_tokens`. |
| 403 | `permission_error` | Read-only key, IP / domain not allowed, account restricted, or a management key used for model calls. | Check the key's restrictions. |
| 403 | `org_member_spend_cap` | An organization member's key must have a spend limit at or under the organization's member ceiling. | Lower the key limit or ask the owner. |
| 404 | `not_found_error` | Unknown model (or the key may not use it), or `preset_not_found`. | Check `GET /v1/models`. |
| 409 | `idempotency_conflict` | A request with this `Idempotency-Key` is still running. | Wait, then retry. |
| 410 | `model_retired` | The model passed its sunset date and has no replacement. The message names what to use. | Switch models. |
| 429 | `rate_limit_error` | Too many requests, concurrent requests or tokens per minute (`tokens_limit_exceeded`), for the key or across the whole account. | Honour `retry-after` and back off. |
| 429 | `insufficient_quota` | The key's spend limit (`daily_` / `weekly_` / `monthly_spend_cap_reached`, `key_limit_reached`) or the account's `daily_spend_limit_reached`. | Raise the limit or wait for the reset. |
| 502 / 504 | `api_error` | Every model tried failed or timed out. | Safe to retry. |
| 503 | `service_unavailable` | The model is temporarily unavailable. | Retry, or use fallbacks. |
| 503 | `model_circuit_open` | Every endpoint of the model keeps failing, so it is skipped for about 30 s. | Pass fallbacks in `models: [...]`; honour `retry-after`. |
| 503 | `server_restarting` | A deploy is draining the server. The request was not run or billed. | Retry after a few seconds. |

## Retrying safely

- The official OpenAI and Anthropic SDKs retry `429` and `5xx` responses with backoff and honour `retry-after`. Configure `max_retries` rather than writing your own loop.
- Send an `Idempotency-Key` header on requests you might retry: a repeat within 24 hours replays the first response instead of running and billing the request again.
- Don't retry `400`, `401`, `402`, `403`, `404` or `410` without changing something.

## Model deprecations

When a model is scheduled for retirement, its responses carry `Deprecation` and `Sunset` headers and `x-ultragpt-model-replacement`. After the sunset date, requests are answered by the replacement (header `x-ultragpt-model-redirected-from`) or fail with `410 model_retired`. Watch the [status page](https://developers.ultragpt.pro/status).

## Getting help

Include the `x-ultragpt-generation-id` response header and the time of the request when contacting [developer support](https://developers.ultragpt.pro/support).

Source: [Errors](https://developers.ultragpt.pro/docs) in the official documentation. The documentation is authoritative if this page differs.
