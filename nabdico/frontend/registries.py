"""Registry validation against controlled vocabularies.

Registries name concrete instances (actors, objects, capabilities); the vocab
names the classes those instances may claim. Drift between the two surfaces
here instead of as wrong verdicts in the runtime rule index.
"""

from pathlib import Path

import yaml


def _load_registry(sandbox_root: Path, name: str) -> dict:
    path = sandbox_root / "registries" / f"{name}.yaml"
    if not path.exists():
        return {}
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def _check(errors: list[str], label: str, value: str | None, allowed: set[str]) -> None:
    if value and allowed and value not in allowed:
        errors.append(f"{label} '{value}' is not in the controlled vocabulary")


def validate_registries(sandbox_root: Path, vocab: dict[str, set[str]]) -> list[str]:
    errors: list[str] = []

    actors = _load_registry(sandbox_root, "actor_registry").get("actors") or []
    actor_ids: set[str] = set()
    for entry in actors:
        actor_id = entry.get("actor_id") or "<missing actor_id>"
        actor_ids.add(actor_id)
        _check(
            errors,
            f"actor_registry {actor_id}: actor_class",
            entry.get("actor_class"),
            vocab.get("actor_classes", set()),
        )
        _check(
            errors,
            f"actor_registry {actor_id}: actor_role",
            entry.get("actor_role"),
            vocab.get("actor_roles", set()),
        )

    objects = _load_registry(sandbox_root, "object_registry").get("objects") or []
    for entry in objects:
        object_id = entry.get("object_id") or "<missing object_id>"
        _check(
            errors,
            f"object_registry {object_id}: object_class",
            entry.get("object_class"),
            vocab.get("object_classes", set()),
        )
        _check(
            errors,
            f"object_registry {object_id}: object_type",
            entry.get("object_type"),
            vocab.get("object_types", set()),
        )
        _check(
            errors,
            f"object_registry {object_id}: direct_object_kind",
            entry.get("direct_object_kind"),
            vocab.get("direct_object_kinds", set()),
        )

    capabilities = _load_registry(sandbox_root, "capability_registry").get("capabilities") or []
    for position, entry in enumerate(capabilities):
        label = f"capability_registry entry {position}"
        capability_actor = entry.get("actor_id")
        if capability_actor and actor_ids and capability_actor not in actor_ids:
            errors.append(f"{label}: actor_id '{capability_actor}' is not in the actor registry")
        _check(
            errors,
            f"{label}: action_class",
            entry.get("action_class"),
            vocab.get("action_classes", set()),
        )
        _check(
            errors,
            f"{label}: object_class",
            entry.get("object_class"),
            vocab.get("object_classes", set()),
        )

    return errors
