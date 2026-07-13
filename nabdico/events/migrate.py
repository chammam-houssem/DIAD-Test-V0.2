"""Loss-free upgrade from typed-event/v0.1 to typed-event/v0.2.

The v0.2 additions are all optional, so upgrading a v0.1 event is a no-op on
the substantive fields: only ``version`` changes, and every v0.2-only field
stays empty. This is deliberately not a data migration — a v0.1 trace loads and
evaluates unchanged (see ``TypedEvent`` and ``nabdico.runtime.events``). The
function exists so callers can normalize a mixed corpus to a single version
without inventing evidence that the v0.1 record never carried.
"""

from __future__ import annotations

from nabdico.events.model import TypedEvent


def upgrade_v01(event: TypedEvent) -> TypedEvent:
    """Return a v0.2 copy of a v0.1 event with no fabricated evidence.

    A v0.1 event carries none of the correlation/authority/provenance fields,
    so the upgraded event leaves them empty. Passing an already-v0.2 event
    returns it unchanged.
    """
    if event.is_v02():
        return event
    return event.model_copy(update={"version": "typed-event/v0.2"})
