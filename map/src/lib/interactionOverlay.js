// interactionOverlay.js
// Local-only persistence for user-authored interactions on the system map
// (the IAD layer). The compiled bundle stays read-only; anything the user maps
// by hand — "actor A acts on object B in action_situation Verification" — is
// stored per scenario in localStorage and merged over the derived map.

const PREFIX = "diad-system-overlay-v1";

function storageKey(scenarioId) {
  return `${PREFIX}:${scenarioId || "__full__"}`;
}

export function loadOverlay(scenarioId) {
  if (typeof window === "undefined") return [];
  try {
    const raw = window.localStorage.getItem(storageKey(scenarioId));
    const parsed = raw ? JSON.parse(raw) : [];
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

export function saveOverlay(scenarioId, interactions) {
  if (typeof window === "undefined") return;
  try {
    window.localStorage.setItem(storageKey(scenarioId), JSON.stringify(interactions));
  } catch {
    /* storage unavailable — authored links stay in memory only */
  }
}

export function clearOverlay(scenarioId) {
  if (typeof window === "undefined") return;
  window.localStorage.removeItem(storageKey(scenarioId));
}
