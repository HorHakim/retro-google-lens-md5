const $ = (id) => document.getElementById(id);

export const els = {
  picker: $("picker"), analysis: $("analysis"), preview: $("preview"),
  loading: $("loading"), error: $("error"), errorText: $("error-text"), result: $("result"),
  query: $("query"), badge: $("badge"), meter: $("meter"), meterFill: $("meter-fill"),
  google: $("btn-google"), emptyNote: $("empty-note"), copy: $("btn-copy"),
  btnNew: $("btn-new"), toast: $("toast"),
  historySection: $("history-section"), history: $("history"),
};

export function levelOf(confidence) {
  if (confidence >= 0.7) return "high";
  if (confidence >= 0.4) return "mid";
  return "low";
}

function show(which) {
  for (const k of ["loading", "error", "result"]) els[k].hidden = k !== which;
}

export function showPicker() {
  els.analysis.hidden = true;
  els.picker.hidden = false;
}

export function showPreview(src) {
  els.picker.hidden = true;
  els.analysis.hidden = false;
  els.preview.src = src;
  show(null);
}

export function showLoading() {
  show("loading");
  els.btnNew.disabled = true;
}

export function showError(message) {
  els.errorText.textContent = message;
  show("error");
  els.btnNew.disabled = false;
}

export function showResult(data) {
  const pct = Math.round(data.confidence * 100);
  const level = levelOf(data.confidence);
  const empty = !data.query.trim();
  els.query.textContent = empty ? "Aucun résultat" : data.query;
  els.badge.textContent = `${pct} %`;
  els.badge.dataset.level = level;
  els.meter.dataset.level = level;
  els.meter.setAttribute("aria-valuenow", String(pct));
  els.meterFill.style.width = `${pct}%`;
  els.emptyNote.hidden = !empty;
  els.copy.hidden = empty;
  els.google.hidden = empty;
  if (!empty) els.google.href = data.google_url;
  if (data.image) els.preview.src = data.image;
  show("result");
  els.btnNew.disabled = false;
}

let toastTimer;
export function toast(message) {
  els.toast.textContent = message;
  els.toast.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => els.toast.classList.remove("show"), 1800);
}

export async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
  } catch {
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.append(ta);
    ta.select();
    const ok = document.execCommand("copy");
    ta.remove();
    if (!ok) return false;
  }
  return true;
}

export function renderHistory(items, onSelect) {
  els.history.replaceChildren();
  els.historySection.hidden = items.length === 0;
  for (const item of items) {
    const li = document.createElement("li");
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "history-item";
    const img = document.createElement("img");
    img.alt = "";
    img.src = item.thumb || "";
    const label = document.createElement("span");
    label.textContent = item.query || "Aucun résultat";
    const badge = document.createElement("span");
    badge.className = "badge";
    badge.dataset.level = levelOf(item.confidence);
    badge.textContent = `${Math.round(item.confidence * 100)} %`;
    btn.append(img, label, badge);
    btn.addEventListener("click", () => onSelect(item));
    li.append(btn);
    els.history.append(li);
  }
}
