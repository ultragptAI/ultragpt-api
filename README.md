# UltraGPT API

Reference documentation and tooling for the **UltraGPT API** — one OpenAI- and Anthropic-compatible API for every model on UltraGPT, billed per request from a prepaid credit balance.

[Documentation](https://developers.ultragpt.pro/docs) · [API reference](https://developers.ultragpt.pro/docs/reference) · [OpenAPI](https://developers.ultragpt.pro/openapi.json) · [Models](https://developers.ultragpt.pro/models) · [Status](https://developers.ultragpt.pro/status) · [Examples](https://github.com/ultragptAI/ultragpt-examples)

> [!IMPORTANT]
> The live [OpenAPI specification](https://developers.ultragpt.pro/openapi.json) and the [developer portal](https://developers.ultragpt.pro/docs) are the source of truth. This repository does not keep a hand-maintained copy of the spec; CI checks these pages against the live spec and fails when they drift.

## At a glance

| | |
| --- | --- |
| Base URL | `https://api.ultragpt.pro/v1` |
| Authentication | `Authorization: Bearer <key>` or `x-api-key: <key>` |
| Key prefixes | `ugpt_live_…`, `ugpt_test_…` — **test keys bill real credits** |
| OpenAI-compatible | `POST /v1/chat/completions`, `/v1/responses`, `/v1/embeddings`, images, audio, files, batches, … |
| Anthropic-compatible | `POST /v1/messages`, `/v1/messages/count_tokens` |
| Model list | `GET /v1/models` or the [catalog](https://developers.ultragpt.pro/models) |
| Spec format | OpenAPI 3.1 |

## Quick start

```bash
export ULTRAGPT_API_KEY='ugpt_...'   # create one at https://developers.ultragpt.pro/

curl https://api.ultragpt.pro/v1/chat/completions \
  -H "Authorization: Bearer $ULTRAGPT_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model": "<model-id>", "messages": [{"role": "user", "content": "Hello!"}]}'
```

Replace `<model-id>` with a current chat model from the [catalog](https://developers.ultragpt.pro/models). Model availability changes, so don't hardcode IDs. This request is billed.

## Guides

| Page | Covers |
| --- | --- |
| [Authentication](docs/authentication.md) | Headers, key types, key hardening |
| [OpenAI-compatible API](docs/openai-compatibility.md) | Chat completions, streaming, fallbacks, request and response shapes |
| [Anthropic-compatible API](docs/anthropic-compatibility.md) | `/v1/messages`, SDK configuration, Claude Code |
| [Errors](docs/errors.md) | Error shapes, status codes, safe retries, deprecations |
| [Rate limits](docs/rate-limits.md) | Per-key limits, headers, spend limits, handling `429` |
| [Endpoints](docs/endpoints.md) | Every operation in the spec (generated) |

## Get the specification

```bash
curl --fail --silent --show-error https://developers.ultragpt.pro/openapi.json -o openapi.json
```

Use it to generate clients or import into API tools. The specification is published under the [UltraGPT API Terms](https://developers.ultragpt.pro/legal/terms). Don't send production keys to untrusted third-party API tools.

## Validating the docs against the spec

```bash
pip install -r requirements-dev.txt
python scripts/validate_openapi.py                    # structure, schema, contract and drift checks
python scripts/validate_openapi.py --write-endpoints  # regenerate docs/endpoints.md after a spec change
```

[`scripts/validate_openapi.py`](scripts/validate_openapi.py) downloads only the public spec — it never sends an authenticated or billed request. It checks that:

1. the spec is structurally valid OpenAPI 3.1 and every `$ref` resolves;
2. it passes `openapi-spec-validator`;
3. every factual claim these docs make (base URL, auth schemes, required fields, error shapes, rate-limit headers) still holds;
4. [`docs/endpoints.md`](docs/endpoints.md) lists exactly the operations in the spec.

The [workflow](.github/workflows/openapi.yml) runs on every pull request and weekly, so spec changes surface quickly.

## Support

- Service health: [status page](https://developers.ultragpt.pro/status)
- Questions and billing: [developer support](https://developers.ultragpt.pro/support)
- Doc errors and feature requests: [ultragpt-community](https://github.com/ultragptAI/ultragpt-community/issues)
- Vulnerabilities: see [SECURITY.md](SECURITY.md) — never in public issues

---

Model names belong to their respective providers. Prices and availability change; see the [developer portal](https://developers.ultragpt.pro/). No license has been granted for this repository yet.
