# Rate limits

- **Requests per minute** and **concurrent requests** are set per key and are the same for every account — there are no usage tiers.
- Each key also has a **tokens-per-minute** limit (input + output). You can lower it per key, not raise it.
- An **account-wide ceiling** applies across all keys of the paying account.
- [Batches](https://developers.ultragpt.pro/docs) of up to 5,000 requests run asynchronously, outside your per-minute limits.

The exact numbers for your key are returned by `GET /v1/key` (`rate_limit.requests_per_minute`, `tokens_per_minute`, `concurrent_requests`). `ugpt_test_` keys have lower limits than live keys.

## Headers

Every `/v1` response carries:

| Header | Meaning |
| --- | --- |
| `x-ratelimit-limit-requests` | Requests per minute allowed for this key |
| `x-ratelimit-remaining-requests` | Requests left in the current window |
| `x-ratelimit-reset-requests` | Time until the window resets, e.g. `23s` |

Token limits are reported in matching `x-ratelimit-*-tokens` headers. A `429` response adds `retry-after` (seconds).

## Spend limits

Separate from rate limits, you control spending:

- an optional **daily spend limit** for the account;
- a **spend limit per key** that resets daily, weekly (Monday, UTC), monthly or never.

`GET /v1/key` reports `limit`, `limit_remaining` and usage per period. Exceeding a spend limit returns `429 insufficient_quota` (see [errors](errors.md)).

## Handling 429

1. Wait for `retry-after` seconds, then retry with exponential backoff and jitter.
2. Let the official SDKs do this for you (`max_retries`).
3. Reduce concurrency, or use the Batch API for bulk work.

Source: [Rate limits](https://developers.ultragpt.pro/docs) in the official documentation.
