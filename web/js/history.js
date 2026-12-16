const KEY = "retro-lens-history";
const MAX = 10;

export function load() {
  try {
    return JSON.parse(localStorage.getItem(KEY)) ?? [];
  } catch {
    return [];
  }
}

export function add(entry) {
  const items = [entry, ...load()].slice(0, MAX);
  try {
    localStorage.setItem(KEY, JSON.stringify(items));
  } catch {
    /* quota dépassé : on ignore */
  }
  return items;
}

export function clear() {
  localStorage.removeItem(KEY);
}
