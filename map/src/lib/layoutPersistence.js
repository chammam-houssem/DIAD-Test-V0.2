// v3: horizontal (left-to-right) statement layout. Bumped so saved positions
// from the earlier top-down layout don't pin chips into the old vertical order.
const PREFIX = "diad-nested-layout-v3";

export function layoutStorageKey(layoutKey) {
  return `${PREFIX}:${layoutKey || "__full__"}`;
}

export function loadLayout(layoutKey) {
  if (typeof window === "undefined") return {};
  try {
    const raw = window.localStorage.getItem(layoutStorageKey(layoutKey));
    return raw ? JSON.parse(raw) : {};
  } catch {
    return {};
  }
}

export function saveLayout(layoutKey, nodes) {
  if (typeof window === "undefined") return;
  const saved = {};
  for (const node of nodes) {
    saved[node.id] = {
      position: node.position,
      width: node.width ?? node.style?.width,
      height: node.height ?? node.style?.height,
    };
  }
  window.localStorage.setItem(layoutStorageKey(layoutKey), JSON.stringify(saved));
}

export function clearLayout(layoutKey) {
  if (typeof window === "undefined") return;
  window.localStorage.removeItem(layoutStorageKey(layoutKey));
}

export function mergeLayout(nodes, saved) {
  return nodes.map((node) => {
    const prior = saved[node.id];
    if (!prior) return node;
    const style = { ...node.style };
    if (prior.width) style.width = prior.width;
    if (prior.height) style.height = prior.height;
    return {
      ...node,
      position: prior.position || node.position,
      style,
    };
  });
}
