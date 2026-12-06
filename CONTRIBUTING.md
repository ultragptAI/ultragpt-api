# Contributing to ultragpt-api

This repository documents the UltraGPT API. The live [OpenAPI specification](https://developers.ultragpt.pro/openapi.json) and the [official documentation](https://developers.ultragpt.pro/docs) are authoritative.

## Reporting a documentation problem

[Open an issue in ultragpt-community](https://github.com/ultragptAI/ultragpt-community/issues) with the page, what it says and what the API actually does. Include the `x-ultragpt-generation-id` header if relevant, and redact keys and request content.

## Changing the docs

- Only document behaviour that appears in the live spec or official documentation. Don't add endpoints, parameters, model IDs or prices that aren't published.
- Don't hardcode model IDs as permanently available; use `<model-id>` placeholders.
- If you add a factual claim that the spec can verify, add a matching check to `check_contract()` in `scripts/validate_openapi.py`.
- Never edit `docs/endpoints.md` by hand; regenerate it with `python scripts/validate_openapi.py --write-endpoints`.
- Don't commit a copy of `openapi.json`.
- CI must never make billed requests or use repository secrets.

Before opening a pull request:

```bash
pip install -r requirements-dev.txt
python scripts/validate_openapi.py
```

## Conduct and licensing

Participation is governed by the [Code of Conduct](https://github.com/ultragptAI/.github/blob/main/CODE_OF_CONDUCT.md). Contributions are subject to the repository's published license, if any. No license has been published yet, so ask the maintainers before reusing or contributing content.
