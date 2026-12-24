"""Lightweight OpenAPI 3.x response contract validator and pagination assertions."""

from __future__ import annotations

import copy
import re
from typing import Any

import allure
from jsonschema import Draft202012Validator, ValidationError

from core.logger import get_logger

logger = get_logger("CONTRACT_ASSERTIONS")

_PATH_PARAM_RE = re.compile(r"\{[^/]+\}")


def _resolve_ref(spec: dict[str, Any], ref: str) -> dict[str, Any]:
    if not ref.startswith("#/"):
        raise ValueError(f"Only local JSON pointer refs are supported, got: {ref!r}")
    node: Any = spec
    for part in ref[2:].split("/"):
        decoded = part.replace("~1", "/").replace("~0", "~")
        if not isinstance(node, dict) or decoded not in node:
            raise KeyError(f"OpenAPI $ref target not found: {ref!r}")
        node = node[decoded]
    if not isinstance(node, dict):
        raise ValueError(f"OpenAPI $ref {ref!r} did not resolve to an object schema")
    return node


def _dereference_schema(
    spec: dict[str, Any], schema: dict[str, Any], _seen: frozenset[str] = frozenset()
) -> dict[str, Any]:
    if "$ref" in schema:
        ref = str(schema["$ref"])
        if ref in _seen:
            return {}
        target = _resolve_ref(spec, ref)
        return _dereference_schema(spec, target, _seen | {ref})

    resolved = copy.deepcopy(schema)
    if isinstance(resolved.get("properties"), dict):
        resolved["properties"] = {
            k: _dereference_schema(spec, v, _seen) if isinstance(v, dict) else v
            for k, v in resolved["properties"].items()
        }
    if isinstance(resolved.get("items"), dict):
        resolved["items"] = _dereference_schema(spec, resolved["items"], _seen)
    for combiner in ("allOf", "anyOf", "oneOf"):
        if isinstance(resolved.get(combiner), list):
            resolved[combiner] = [
                _dereference_schema(spec, item, _seen) if isinstance(item, dict) else item
                for item in resolved[combiner]
            ]
    return resolved


def _match_path_template(spec_paths: dict[str, Any], request_path: str) -> str:
    clean_path = request_path.split("?", 1)[0]
    if clean_path in spec_paths:
        return clean_path
    for template in spec_paths:
        pattern = "^" + _PATH_PARAM_RE.sub(r"[^/]+", re.escape(template).replace(r"\{", "{"))
        pattern = pattern.replace(r"\}", "}") + "$"
        if re.match(pattern, clean_path):
            return template
    raise AssertionError(
        f"Path {clean_path!r} is not defined in OpenAPI spec. Known paths: {sorted(spec_paths)}"
    )


@allure.step("Validate OpenAPI contract for {method} {path} -> {status_code}")
def validate_openapi_response(
    spec: dict[str, Any],
    path: str,
    method: str,
    status_code: int,
    payload: Any = None,
    content_type: str = "application/json",
) -> None:
    """Validate an HTTP response status code and JSON body against an OpenAPI 3.x spec."""
    paths = spec.get("paths")
    if not isinstance(paths, dict):
        raise ValueError("OpenAPI spec is missing a valid 'paths' object")

    matched_template = _match_path_template(paths, path)
    path_item = paths[matched_template]
    operation = path_item.get(method.lower())
    if not isinstance(operation, dict):
        raise AssertionError(
            f"Method {method.upper()} not defined for {matched_template!r} in OpenAPI spec"
        )

    responses = operation.get("responses") or {}
    status_key = str(status_code)
    response_spec = responses.get(status_key) or responses.get("default")
    if not isinstance(response_spec, dict):
        raise AssertionError(
            f"Status code {status_code} not documented for {method.upper()} {matched_template}. "
            f"Defined statuses: {sorted(responses)}"
        )

    content = response_spec.get("content") or {}
    media_spec = content.get(content_type)
    if not media_spec:
        # No JSON schema declared for this response (e.g. 204 No Content).
        logger.info("No %s schema defined for %s %s %s", content_type, method, path, status_code)
        return

    raw_schema = media_spec.get("schema")
    if not isinstance(raw_schema, dict):
        return

    resolved_schema = _dereference_schema(spec, raw_schema)
    validator = Draft202012Validator(
        resolved_schema, format_checker=Draft202012Validator.FORMAT_CHECKER
    )
    errors = sorted(validator.iter_errors(payload), key=lambda err: list(err.path))
    if errors:
        formatted = "; ".join(
            f"{'.'.join(str(p) for p in err.path) or '<root>'}: {err.message}" for err in errors
        )
        raise AssertionError(
            f"OpenAPI contract violation for {method.upper()} {matched_template} "
            f"({status_code}): {formatted}"
        )


@allure.step("Assert pagination envelope")
def assert_pagination_envelope(
    payload: dict[str, Any],
    items_key: str = "items",
    total_key: str = "total",
    page_key: str | None = None,
    limit_key: str | None = None,
    min_items: int = 0,
    max_items: int | None = None,
) -> None:
    """Validate common list-endpoint pagination envelope invariants."""
    if not isinstance(payload, dict):
        raise AssertionError(f"Expected pagination envelope dict, got {type(payload).__name__}")
    for key in (items_key, total_key):
        if key not in payload:
            raise AssertionError(
                f"Pagination envelope missing required key {key!r}. Keys: {sorted(payload)}"
            )

    items = payload[items_key]
    total = payload[total_key]
    if not isinstance(items, list):
        raise AssertionError(f"Field {items_key!r} must be a list, got {type(items).__name__}")
    if isinstance(total, bool) or not isinstance(total, int) or total < 0:
        raise AssertionError(f"Field {total_key!r} must be a non-negative int, got {total!r}")
    if len(items) < min_items:
        raise AssertionError(f"Expected at least {min_items} items, got {len(items)}")
    if max_items is not None and len(items) > max_items:
        raise AssertionError(f"Expected at most {max_items} items, got {len(items)}")
    if total < len(items):
        raise AssertionError(
            f"Pagination invariant violated: {total_key}={total} < len({items_key})={len(items)}"
        )

    if page_key is not None:
        page_val = payload.get(page_key)
        if isinstance(page_val, bool) or not isinstance(page_val, int) or page_val < 1:
            raise AssertionError(f"Field {page_key!r} must be an int >= 1, got {page_val!r}")

    if limit_key is not None:
        limit_val = payload.get(limit_key)
        if isinstance(limit_val, bool) or not isinstance(limit_val, int) or limit_val < 1:
            raise AssertionError(f"Field {limit_key!r} must be an int >= 1, got {limit_val!r}")
        if len(items) > limit_val:
            raise AssertionError(
                f"Pagination invariant violated: len({items_key})={len(items)} > "
                f"{limit_key}={limit_val}"
            )


__all__ = ["ValidationError", "assert_pagination_envelope", "validate_openapi_response"]
