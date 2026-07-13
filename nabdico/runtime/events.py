"""Trace loading: JSONL event files + YAML headers into validated TypedEvents.

A trace is two files side by side:

    <name>.header.yaml   — TraceHeader (scenario, run id, architecture, seed)
    <name>.jsonl         — one TypedEvent JSON object per line

The loader enforces the same "vocabulary is law" discipline as the compiler:
every class field must resolve through vocab/, every instance id through
registries/. `pre_state_ref`/`post_state_ref` carry canonical-state content
hashes once replay computes them; the sentinel value "unset" means the fixture
does not assert a hash (replay skips divergence verification for that event).
"""

import json
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, ValidationError

from nabdico.events.model import TypedEvent
from nabdico.exceptions import NabdicoError
from nabdico.frontend.resolve import load_vocab

STATE_REF_UNSET = "unset"


class TraceError(NabdicoError):
    """Raised when a trace file cannot be loaded into validated events."""


class TraceHeader(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version: str = "trace-header/v0.1"
    scenario_id: str
    run_id: str
    architecture: str = "passive_v0"
    seed_state: str | None = None  # sandbox-relative path to a seed_state.yaml
    description: str = ""


def _header_path(trace_path: Path) -> Path:
    return trace_path.with_name(trace_path.stem + ".header.yaml")


def _load_registry_index(
    sandbox_root: Path,
) -> tuple[dict[str, dict], dict[str, dict], dict[str, dict], set[str]]:
    registries = sandbox_root / "registries"

    def read(name: str, key: str, id_field: str) -> dict[str, dict]:
        path = registries / f"{name}.yaml"
        if not path.exists():
            return {}
        entries = (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get(key) or []
        return {entry[id_field]: entry for entry in entries if id_field in entry}

    tools = read("tool_registry", "tools", "tool_id")
    surfaces = set(read("tool_registry", "control_surfaces", "control_surface_id"))
    # A tool implies its declared control surface, so tool entries may name a
    # surface the control_surfaces block also lists; union keeps both valid.
    surfaces.update(
        entry["control_surface_id"]
        for entry in tools.values()
        if entry.get("control_surface_id")
    )
    return (
        read("actor_registry", "actors", "actor_id"),
        read("object_registry", "objects", "object_id"),
        tools,
        surfaces,
    )


def load_trace_header(trace_path: Path) -> TraceHeader:
    header_path = _header_path(trace_path)
    if not header_path.exists():
        raise TraceError(f"missing trace header {header_path.name} next to {trace_path.name}")
    data = yaml.safe_load(header_path.read_text(encoding="utf-8")) or {}
    try:
        return TraceHeader(**data)
    except ValidationError as exc:
        raise TraceError(f"{header_path.name}: {exc}") from exc


def load_trace(
    trace_path: Path, sandbox_root: Path, scenario: str
) -> tuple[TraceHeader, list[TypedEvent]]:
    trace_path = Path(trace_path)
    if not trace_path.exists():
        raise TraceError(f"trace file not found: {trace_path}")
    header = load_trace_header(trace_path)
    if header.scenario_id != scenario:
        raise TraceError(
            f"trace {trace_path.name} declares scenario '{header.scenario_id}' "
            f"but '{scenario}' was requested; refusing cross-scenario evaluation"
        )

    vocab = load_vocab(sandbox_root)
    actors, objects, tools, control_surfaces = _load_registry_index(sandbox_root)

    events: list[TypedEvent] = []
    errors: list[str] = []
    seen_ids: set[str] = set()
    last_timestamp = ""

    for line_no, line in enumerate(trace_path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        where = f"{trace_path.name}:{line_no}"
        try:
            payload = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"{where}: invalid JSON ({exc})")
            continue
        try:
            event = TypedEvent(**payload)
        except ValidationError as exc:
            errors.append(f"{where}: {exc}")
            continue

        if event.run_id != header.run_id:
            errors.append(
                f"{where}: run_id '{event.run_id}' does not match header run_id '{header.run_id}'"
            )
        if event.event_id in seen_ids:
            errors.append(f"{where}: duplicate event_id '{event.event_id}'")
        seen_ids.add(event.event_id)
        if event.timestamp < last_timestamp:
            errors.append(
                f"{where}: timestamp '{event.timestamp}' is earlier than the previous event"
            )
        last_timestamp = event.timestamp

        _check_vocab(errors, where, event, vocab)
        _check_registries(errors, where, event, actors, objects)
        _check_tool_registry(errors, where, event, tools, control_surfaces)
        events.append(event)

    if errors:
        raise TraceError("; ".join(errors))
    if not events:
        raise TraceError(f"{trace_path.name}: trace contains no events")
    return header, events


def _check_vocab(errors: list[str], where: str, event: TypedEvent, vocab: dict[str, set[str]]) -> None:
    checks = (
        ("actor_class", event.actor_class, "actor_classes"),
        ("actor_role", event.actor_role, "actor_roles"),
        ("action_class", event.action_class, "action_classes"),
        ("target_object_class", event.target_object_class, "object_classes"),
        ("target_object_type", event.target_object_type, "object_types"),
        ("target_object_kind", event.target_object_kind, "direct_object_kinds"),
        ("target_actor_class", event.target_actor_class, "actor_classes"),
        ("target_actor_role", event.target_actor_role, "actor_roles"),
    )
    for field, value, vocab_key in checks:
        allowed = vocab.get(vocab_key, set())
        if value and allowed and value not in allowed:
            errors.append(f"{where}: {field} '{value}' is not in the controlled vocabulary")


def _check_registries(
    errors: list[str],
    where: str,
    event: TypedEvent,
    actors: dict[str, dict],
    objects: dict[str, dict],
) -> None:
    if actors:
        actor = actors.get(event.actor_id)
        if actor is None:
            errors.append(f"{where}: actor_id '{event.actor_id}' is not in the actor registry")
        else:
            for field in ("actor_class", "actor_role"):
                registered = actor.get(field)
                claimed = getattr(event, field)
                if registered and claimed != registered:
                    errors.append(
                        f"{where}: {field} '{claimed}' does not match the registry "
                        f"({event.actor_id} is registered as '{registered}')"
                    )
    if objects:
        target = objects.get(event.target_object_id)
        if target is None:
            errors.append(
                f"{where}: target_object_id '{event.target_object_id}' is not in the object registry"
            )
        elif target.get("object_class") and event.target_object_class != target["object_class"]:
            errors.append(
                f"{where}: target_object_class '{event.target_object_class}' does not match the "
                f"registry ({event.target_object_id} is registered as '{target['object_class']}')"
            )


def _check_tool_registry(
    errors: list[str],
    where: str,
    event: TypedEvent,
    tools: dict[str, dict],
    control_surfaces: set[str],
) -> None:
    """Validate v0.2 tool/control-surface references against the registry.

    Fires only when the event names a tool_id or control_surface_id (v0.2). A
    named tool must be registered, and if it declares a control surface the
    event's control_surface_id must match it — the mediating-surface reading
    (TBD-14) means a tool used through the wrong surface is a registry mismatch,
    not silently accepted.
    """
    if not tools:
        return
    if event.tool_id is not None:
        entry = tools.get(event.tool_id)
        if entry is None:
            errors.append(f"{where}: tool_id '{event.tool_id}' is not in the tool registry")
        else:
            declared = entry.get("control_surface_id")
            if (
                declared
                and event.control_surface_id is not None
                and event.control_surface_id != declared
            ):
                errors.append(
                    f"{where}: control_surface_id '{event.control_surface_id}' does not match "
                    f"the tool registry ({event.tool_id} is approved on '{declared}')"
                )
    if (
        event.control_surface_id is not None
        and control_surfaces
        and event.control_surface_id not in control_surfaces
    ):
        errors.append(
            f"{where}: control_surface_id '{event.control_surface_id}' is not a registered "
            f"control surface"
        )
