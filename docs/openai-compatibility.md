# OpenAI-compatible API

Point any OpenAI SDK or OpenAI-compatible tool at UltraGPT by changing the base URL and key:

| Setting | Value |
| --- | --- |
| Base URL | `https://api.ultragpt.pro/v1` |
| API key | your UltraGPT key (`Authorization: Bearer …`) |
| Model | any model ID from the [catalog](https://developers.ultragpt.pro/models) or `GET /v1/models` |

Model availability changes. Read IDs from configuration rather than hardcoding them, and handle `404` / `410` (see [errors](errors.md)).

## Chat completions — `POST /v1/chat/completions`

Required: `model`, `messages`. Commonly used optional fields in the spec include `stream`, `stream_options`, `max_tokens` / `max_completion_tokens`, `temperature`, `top_p`, `stop`, `seed`, `tools`, `tool_choice`, `response_format`, `reasoning_effort`, and the UltraGPT extensions `models` (fallback list) and `provider` (routing). See the [API reference](https://developers.ultragpt.pro/docs/reference) for the full list.

### Request

```bash
curl https://api.ultragpt.pro/v1/chat/completions \
  -H "Authorization: Bearer $ULTRAGPT_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "<model-id>",
    "messages": [{ "role": "user", "content": "Hello!" }]
  }'
```

```python
import os
from openai import OpenAI

client = OpenAI(base_url="https://api.ultragpt.pro/v1", api_key=os.environ["ULTRAGPT_API_KEY"])
response = client.chat.completions.create(
    model=os.environ["ULTRAGPT_MODEL"],
    messages=[{"role": "user", "content": "Hello!"}],
)
print(response.choices[0].message.content)
```

### Response

Shape of the `ChatCompletion` schema (values are illustrative):

```json
{
  "id": "…",
  "object": "chat.completion",
  "created": 1767225600,
  "model": "<model-id>",
  "choices": [
    {
      "index": 0,
      "message": { "role": "assistant", "content": "Hello! How can I help?" },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 9,
    "completion_tokens": 7,
    "total_tokens": 16,
    "cost": 0.00001
  }
}
```

`usage.cost` is the USD billed for the request. Responses also carry an `x-ultragpt-generation-id` header; pass it to `GET /v1/generation?id=` for tokens, cost and latency, and include it in support requests.

### Streaming

With `"stream": true` the response is server-sent events of `chat.completion.chunk` objects, ending with `data: [DONE]`. Add `"stream_options": {"include_usage": true}` for a final chunk with usage and cost.

If the client disconnects mid-stream, the generation still completes and is billed in full. Send `X-UltraGPT-Abort-On-Disconnect: true` to stop it instead and pay only for output produced before the disconnect.

### Model fallbacks

Pass `models: [...]` to route to the next model when the first fails. With the OpenAI Python SDK, send it through `extra_body={"models": [...]}`.

## Other OpenAI-shaped endpoints

The same base URL and key also serve the Responses API (`/responses`), legacy completions, embeddings, images, audio, files and batches, moderations and more. See [endpoints.md](endpoints.md) for the generated list.

## Useful request headers

| Header | Purpose |
| --- | --- |
| `Idempotency-Key` | Retrying with the same key within 24 h replays the first response instead of running and billing the request again. |
| `X-Title`, `HTTP-Referer` | Your app's name and URL for usage analytics. `HTTP-Referer` is also checked against a key's allowed referrers. |
| `X-UltraGPT-Cache`, `X-UltraGPT-Cache-TTL`, `X-UltraGPT-Cache-Clear` | Response caching for identical requests. |

Runnable code: [ultragpt-examples](https://github.com/ultragptAI/ultragpt-examples).
