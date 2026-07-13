"""Spec-lock drift test for the OTel compatibility manifest (WP-1/WP-3 groundwork).

Self-contained: imports only stdlib + yaml, never nabdico runtime code.
Asserts that docs/otel_compatibility_manifest.yaml is well-formed, that the
upstream pin is present, and that each committed OTLP-JSON fixture under
tests/fixtures/otlp/ carries the attributes the manifest declares required.
Normalization/equivalence testing is WP-4+, not here.
"""

import json
import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "docs" / "otel_compatibility_manifest.yaml"
FIXTURES_DIR = ROOT / "tests" / "fixtures" / "otlp"

# OTLP span kind numbers (opentelemetry-proto).
SPAN_KIND_CLIENT = 3
SPAN_KIND_SERVER = 2


def load_manifest():
    return yaml.safe_load(MANIFEST_PATH.read_text(encoding="utf-8"))


def load_fixture(name):
    return json.loads((FIXTURES_DIR / name).read_text(encoding="utf-8"))


def iter_spans(fixture):
    for resource_spans in fixture.get("resourceSpans", []):
        for scope_spans in resource_spans.get("scopeSpans", []):
            for span in scope_spans.get("spans", []):
                yield span


def attr_keys(span):
    return {attr["key"] for attr in span.get("attributes", [])}


def attr_value(span, key):
    for attr in span.get("attributes", []):
        if attr["key"] == key:
            return next(iter(attr["value"].values()))
    return None


def spans_for_operation(fixture, operation):
    spans = list(iter_spans(fixture))
    if operation == "mcp_client":
        return [s for s in spans if s.get("kind") == SPAN_KIND_CLIENT and "mcp.method.name" in attr_keys(s)]
    if operation == "mcp_server":
        return [s for s in spans if s.get("kind") == SPAN_KIND_SERVER and "mcp.method.name" in attr_keys(s)]
    return [s for s in spans if attr_value(s, "gen_ai.operation.name") == operation]


def test_manifest_parses_and_pin_is_present():
    manifest = load_manifest()
    upstream = manifest["upstream"]
    assert re.fullmatch(r"[0-9a-f]{40}", upstream["pinned_commit"]), (
        "upstream.pinned_commit must be a full 40-hex commit SHA (D-1: pin, don't track)"
    )
    assert upstream["repository"].startswith("https://github.com/open-telemetry/")
    # typed-event/v0.2 drafted 2026-07-12 (WP-2); the adapter that consumes OTLP
    # is still WP-4 (adapter_version none-yet), so the pin surface is unchanged.
    assert manifest["compatibility"]["typed_event_version"] == "typed-event/v0.2"
    assert manifest["relied_upon"]["mcp_attributes"], "MCP attribute list must not be empty"


def test_fixture_requirements_cover_committed_fixtures():
    manifest = load_manifest()
    required_names = set(manifest["fixture_requirements"])
    committed_names = {p.name for p in FIXTURES_DIR.glob("*.json")}
    assert required_names == committed_names, (
        "manifest fixture_requirements and tests/fixtures/otlp/ contents must stay in sync"
    )


@pytest.mark.parametrize("fixture_name", sorted(yaml.safe_load(MANIFEST_PATH.read_text(encoding="utf-8"))["fixture_requirements"]))
def test_fixture_carries_required_attributes(fixture_name):
    manifest = load_manifest()
    fixture = load_fixture(fixture_name)

    header = fixture["_fixture"]
    assert header["status"] == "draft"
    assert header["pinned_commit"] == manifest["upstream"]["pinned_commit"], (
        f"{fixture_name} was authored against a different upstream pin; re-verify it against the manifest"
    )

    for spec in manifest["fixture_requirements"][fixture_name]["spans"]:
        matching = spans_for_operation(fixture, spec["operation"])
        assert matching, f"{fixture_name}: no span found for operation {spec['operation']!r}"
        missing = [
            (span.get("spanId"), sorted(set(spec["required_attributes"]) - attr_keys(span)))
            for span in matching
            if not set(spec["required_attributes"]) <= attr_keys(span)
        ]
        assert not missing, f"{fixture_name}: spans missing required attributes for {spec['operation']!r}: {missing}"


def test_mcp_pair_is_coherent():
    fixture = load_fixture("mcp_client_server_pair.json")
    client = spans_for_operation(fixture, "mcp_client")[0]
    server = spans_for_operation(fixture, "mcp_server")[0]
    assert client["traceId"] == server["traceId"], "server span must share the client trace (propagated context)"
    assert server["parentSpanId"] == client["spanId"], "server span must parent onto the client span"
    assert attr_value(client, "mcp.session.id") == attr_value(server, "mcp.session.id")
    assert attr_value(client, "mcp.method.name") == attr_value(server, "mcp.method.name") == "tools/call"
