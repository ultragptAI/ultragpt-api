"""Validate the live UltraGPT OpenAPI specification and check this repository's
documentation against it.

The live specification at https://developers.ultragpt.pro/openapi.json is the
source of truth. This script never sends an authenticated or billed request: it
only downloads the public specification.

    python scripts/validate_openapi.py                  # validate + contract + drift check
    python scripts/validate_openapi.py --spec file.json # use a local copy
    python scripts/validate_openapi.py --write-endpoints  # regenerate docs/endpoints.md

Checks:
  1. Structure  – OpenAPI 3.1, info, servers, security schemes, every operation
                  has a summary and responses, every $ref resolves.
  2. Full schema validation with openapi-spec-validator, when installed.
  3. Contract   – each factual claim the docs in this repository make about the
                  API (base URL, auth, required fields, error shapes, headers)
                  still holds in the live spec.
  4. Drift      – docs/endpoints.md matches the endpoints in the spec.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from pathlib import Path

SPEC_URL = "https://developers.ultragpt.pro/openapi.json"
ROOT = Path(__file__).resolve().parent.parent
ENDPOINTS_MD = ROOT / "docs" / "endpoints.md"
HTTP_METHODS = ("get", "put", "post", "delete", "options", "head", "patch", "trace")


# --------------------------------------------------------------------------- io
def load_spec(source: str | None) -> dict:
    if source:
        return json.loads(Path(source).read_text(encoding="utf-8"))
    req = urllib.request.Request(SPEC_URL, headers={"User-Agent": "ultragpt-api-docs-validator"})
    with urllib.request.urlopen(req, timeout=60) as resp:  # noqa: S310 - fixed https URL
        return json.loads(resp.read().decode("utf-8"))


def resolve(spec: dict, ref: str):
    if not ref.startswith("#/"):
        raise KeyError(f"external $ref not supported: {ref}")
    node = spec
    for part in ref[2:].split("/"):
        node = node[part.replace("~1", "/").replace("~0", "~")]
    return node


def operations(spec: dict):
    for path, item in spec.get("paths", {}).items():
        for method in HTTP_METHODS:
            if method in item:
                yield path, method, item[method]


# --------------------------------------------------------------- 1. structure
def check_structure(spec: dict) -> list[str]:
    errors: list[str] = []
    if not str(spec.get("openapi", "")).startswith("3.1"):
        errors.append(f"expected OpenAPI 3.1.x, got {spec.get('openapi')!r}")
    for field in ("title", "version"):
        if not spec.get("info", {}).get(field):
            errors.append(f"info.{field} is missing")
    if not spec.get("servers"):
        errors.append("servers is empty")
    if not spec.get("paths"):
        errors.append("paths is empty")

    for path, method, op in operations(spec):
        where = f"{method.upper()} {path}"
        if not op.get("summary"):
            errors.append(f"{where}: missing summary")
        if not op.get("responses"):
            errors.append(f"{where}: missing responses")

    def walk(node, trail):
        if isinstance(node, dict):
            ref = node.get("$ref")
            if isinstance(ref, str):
                try:
                    resolve(spec, ref)
                except (KeyError, TypeError):
                    errors.append(f"unresolved $ref {ref} at {trail}")
            for k, v in node.items():
                walk(v, f"{trail}/{k}")
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{trail}/{i}")

    walk(spec, "#")
    return errors


# ------------------------------------------------------- 2. full validation
def check_with_validator(spec: dict) -> tuple[list[str], bool]:
    try:
        from openapi_spec_validator import validate  # type: ignore
    except ImportError:
        return [], False
    try:
        validate(spec)
    except Exception as exc:  # noqa: BLE001 - report any validator failure
        return [f"openapi-spec-validator: {str(exc).splitlines()[0]}"], True
    return [], True


# ---------------------------------------------------------------- 3. contract
def schema_of(spec, path, method, media="application/json"):
    body = spec["paths"][path][method]["requestBody"]["content"][media]["schema"]
    return resolve(spec, body["$ref"]) if "$ref" in body else body


def param_names(spec, path, method):
    names = set()
    for p in spec["paths"][path][method].get("parameters", []):
        p = resolve(spec, p["$ref"]) if "$ref" in p else p
        names.add(p["name"].lower())
    return names


def check_contract(spec: dict) -> list[str]:
    """Each lambda encodes one statement made in README.md or docs/*.md."""
    comps = spec.get("components", {})
    schemes = comps.get("securitySchemes", {})
    claims = {
        "base URL is https://api.ultragpt.pro/v1":
            lambda: spec["servers"][0]["url"].rstrip("/") == "https://api.ultragpt.pro/v1",
        "auth: HTTP bearer scheme":
            lambda: any(s.get("type") == "http" and s.get("scheme") == "bearer" for s in schemes.values()),
        "auth: x-api-key header scheme":
            lambda: any(s.get("type") == "apiKey" and s.get("in") == "header"
                        and s.get("name", "").lower() == "x-api-key" for s in schemes.values()),
        "POST /chat/completions requires model and messages":
            lambda: {"model", "messages"} <= set(schema_of(spec, "/chat/completions", "post")["required"]),
        "POST /chat/completions accepts stream, stream_options, models (fallbacks)":
            lambda: {"stream", "stream_options", "models"} <= set(schema_of(spec, "/chat/completions", "post")["properties"]),
        "POST /messages requires model, max_tokens and messages":
            lambda: {"model", "max_tokens", "messages"} <= set(schema_of(spec, "/messages", "post")["required"]),
        "POST /messages/count_tokens exists":
            lambda: "post" in spec["paths"]["/messages/count_tokens"],
        "POST /embeddings requires model and input":
            lambda: {"model", "input"} <= set(schema_of(spec, "/embeddings", "post")["required"]),
        "GET /models, /key, /credits, /generation exist":
            lambda: all("get" in spec["paths"][p] for p in ("/models", "/key", "/credits", "/generation")),
        "Idempotency-Key header on chat completions and messages":
            lambda: all("idempotency-key" in param_names(spec, p, "post") for p in ("/chat/completions", "/messages")),
        "OpenAI error shape: error.message and error.type required":
            lambda: {"message", "type"} <= set(comps["schemas"]["Error"]["properties"]["error"]["required"]),
        "Anthropic error shape: type and error{type,message}":
            lambda: {"type", "error"} <= set(comps["schemas"]["AnthropicError"]["required"]),
        "429 response carries retry-after and x-ratelimit-* headers":
            lambda: {"retry-after", "x-ratelimit-limit-requests", "x-ratelimit-remaining-requests",
                     "x-ratelimit-reset-requests"} <= {h.lower() for h in comps["responses"]["RateLimited"]["headers"]},
        "chat responses expose x-ultragpt-generation-id":
            lambda: "x-ultragpt-generation-id" in
                    {h.lower() for h in spec["paths"]["/chat/completions"]["post"]["responses"]["200"].get("headers", {})},
        "Usage.cost reports the USD billed":
            lambda: "cost" in comps["schemas"]["Usage"]["properties"],
    }
    errors = []
    for claim, test in claims.items():
        try:
            ok = bool(test())
        except (KeyError, IndexError, TypeError):
            ok = False
        if not ok:
            errors.append(f"documented claim no longer holds: {claim}")
    return errors


# ------------------------------------------------------------------- 4. drift
def render_endpoints(spec: dict) -> str:
    tag_desc = {t["name"]: t.get("description", "") for t in spec.get("tags", [])}
    order = [t["name"] for t in spec.get("tags", [])]
    groups: dict[str, list[tuple[str, str, str]]] = {}
    for path, method, op in operations(spec):
        tag = (op.get("tags") or ["Other"])[0]
        groups.setdefault(tag, []).append((method.upper(), path, op.get("summary", "").strip()))
    for tag in groups:
        if tag not in order:
            order.append(tag)

    lines = [
        "# Endpoints",
        "",
        "<!-- Generated by scripts/validate_openapi.py --write-endpoints. Do not edit by hand. -->",
        "",
        f"Generated from the live [OpenAPI specification]({SPEC_URL}) "
        f"(`info.version` {spec.get('info', {}).get('version', '?')}). "
        "All paths are relative to `https://api.ultragpt.pro/v1`. "
        "The specification and the [API reference](https://developers.ultragpt.pro/docs/reference) "
        "are authoritative; CI fails when this page falls out of date.",
        "",
    ]
    for tag in order:
        if tag not in groups:
            continue
        lines += [f"## {tag}", ""]
        if tag_desc.get(tag):
            lines += [tag_desc[tag], ""]
        lines += ["| Method | Path | Summary |", "| --- | --- | --- |"]
        for method, path, summary in groups[tag]:
            summary = summary.replace("|", r"\|")
            lines.append(f"| `{method}` | `{path}` | {summary} |")
        lines.append("")
    total = sum(len(v) for v in groups.values())
    lines.append(f"{total} operations across {len(spec.get('paths', {}))} paths.")
    return "\n".join(lines) + "\n"


def check_drift(spec: dict) -> list[str]:
    expected = render_endpoints(spec)
    # The spec version line changes on every release; compare without it.
    strip = lambda s: "\n".join(l for l in s.splitlines() if not l.startswith("Generated from the live"))  # noqa: E731
    current = ENDPOINTS_MD.read_text(encoding="utf-8") if ENDPOINTS_MD.exists() else ""
    if strip(current) != strip(expected):
        return ["docs/endpoints.md is out of date with the live spec; "
                "run: python scripts/validate_openapi.py --write-endpoints"]
    return []


# -------------------------------------------------------------------- main
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--spec", help="path to a local openapi.json instead of the live URL")
    ap.add_argument("--write-endpoints", action="store_true", help="regenerate docs/endpoints.md")
    args = ap.parse_args()

    spec = load_spec(args.spec)
    print(f"spec: {spec.get('info', {}).get('title')} {spec.get('info', {}).get('version')} "
          f"(OpenAPI {spec.get('openapi')}), {sum(1 for _ in operations(spec))} operations")

    if args.write_endpoints:
        ENDPOINTS_MD.write_text(render_endpoints(spec), encoding="utf-8")
        print(f"wrote {ENDPOINTS_MD.relative_to(ROOT)}")

    failures = 0
    sections = [("structure", check_structure(spec))]
    validator_errors, ran = check_with_validator(spec)
    sections.append(("openapi-spec-validator" + ("" if ran else " (not installed, skipped)"), validator_errors))
    sections += [("contract", check_contract(spec)), ("endpoints drift", check_drift(spec))]
    for name, errors in sections:
        print(f"[{'FAIL' if errors else 'ok'}] {name}")
        for e in errors:
            print(f"    - {e}")
        failures += len(errors)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
