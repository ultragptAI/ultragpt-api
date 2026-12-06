# Anthropic-compatible API

`POST /v1/messages` implements the Anthropic Messages API — system prompts, images, documents, tool use, thinking, `cache_control` and streaming events — for **every chat model** in the catalog, not only Anthropic models. `POST /v1/messages/count_tokens` estimates prompt tokens in the same format.

| Setting | Value |
| --- | --- |
| Base URL for Anthropic SDKs | `https://api.ultragpt.pro` (the SDK appends `/v1/messages`) |
| Auth | `x-api-key: <key>` or `Authorization: Bearer <key>` |
| Version header | `anthropic-version` (SDKs send it automatically; the docs' cURL example uses `2023-06-01`) |
| Required body fields | `model`, `max_tokens`, `messages` |

## cURL

```bash
curl https://api.ultragpt.pro/v1/messages \
  -H "x-api-key: $ULTRAGPT_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "<model-id>",
    "max_tokens": 1024,
    "messages": [{ "role": "user", "content": "Hello!" }]
  }'
```

## Python

```python
import os
import anthropic

client = anthropic.Anthropic(base_url="https://api.ultragpt.pro", api_key=os.environ["ULTRAGPT_API_KEY"])
message = client.messages.create(
    model=os.environ["ULTRAGPT_MODEL"],
    max_tokens=1024,
    messages=[{"role": "user", "content": "Hello!"}],
)
print(message.content[0].text)
```

## Response

Shape of the `AnthropicMessage` schema (values are illustrative):

```json
{
  "id": "…",
  "type": "message",
  "role": "assistant",
  "model": "<model-id>",
  "content": [{ "type": "text", "text": "Hello! How can I help?" }],
  "stop_reason": "end_turn",
  "stop_sequence": null,
  "usage": { "input_tokens": 9, "output_tokens": 7 }
}
```

Errors on this endpoint use the Anthropic shape: `{"type": "error", "error": {"type": "…", "message": "…"}}`.

## Claude Code and other tools

The official documentation has step-by-step setup for Claude Code (via `ANTHROPIC_BASE_URL` and `ANTHROPIC_AUTH_TOKEN`), Cursor, Cline, Codex CLI and others: see [Anthropic SDK & Claude Code](https://developers.ultragpt.pro/docs) and [Integrations](https://developers.ultragpt.pro/integrations).

Runnable code: [ultragpt-examples](https://github.com/ultragptAI/ultragpt-examples).
