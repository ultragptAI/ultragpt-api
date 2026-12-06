# Authentication

Every request needs an API key. Create one in the [developer portal](https://developers.ultragpt.pro/).

## Sending the key

UltraGPT accepts the key in either header:

| Header | Typical client |
| --- | --- |
| `Authorization: Bearer <key>` | OpenAI SDKs, cURL, most HTTP tools |
| `x-api-key: <key>` | Anthropic SDKs |

```bash
curl https://api.ultragpt.pro/v1/models \
  -H "Authorization: Bearer $ULTRAGPT_API_KEY"
```

## Key types

Keys start with `ugpt_live_` or `ugpt_test_`.

> [!WARNING]
> **Test keys bill real credits.** `ugpt_test_` keys have lower rate limits, but every request that generates output is charged to your balance exactly like a live key.

Management keys manage other keys (`/keys`) and presets; they cannot call models.

## Hardening a key

In the portal's API keys page you can give each key:

- a monthly spend cap, or a spend limit that resets daily, weekly, monthly or never;
- a model allowlist;
- a lower requests-per-minute or tokens-per-minute limit;
- an expiry date;
- a read-only scope (no billed calls);
- an IP / CIDR allowlist;
- for keys used in a browser, allowed domains checked against `Origin` / `Referer`.

Rotating a key replaces its secret, with an optional grace period for the old one. A revoked key stops working immediately.

Inspect the calling key's limits and spend with `GET /v1/key`, and the balance with `GET /v1/credits`.

## Handling keys safely

- Store keys in environment variables or a secrets manager, never in source code, issues or screenshots.
- Use a separate, spend-capped key per application or environment.
- If a key leaks, revoke it in the portal first, then follow [SECURITY.md](../SECURITY.md).

Source: [Authentication](https://developers.ultragpt.pro/docs) in the official documentation.
