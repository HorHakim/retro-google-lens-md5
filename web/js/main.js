import { analyze } from "./api.js";
import * as history from "./history.js";
import { MAX_BYTES, prepare, thumbnail, validate } from "./image.js";
import * as ui from "./ui.js";

const dropzone = document.getElementById("dropzone");
const inputFile = document.getElementById("input-file");
const inputCamera = document.getElementById("input-camera");

let busy = false;
let lastFile = null;
let previewUrl = null;

async function handleFile(file) {
  if (busy) return;
  const problem = validate(file);
  if (problem) return fail(problem, file);
  if (file.size > MAX_BYTES * 3) return fail("Fichier trop volumineux.", file);

  lastFile = file;
  if (previewUrl) URL.revokeObjectURL(previewUrl);
  previewUrl = URL.createObjectURL(file);
  ui.showPreview(previewUrl);
  await run(file);
}

function fail(message, file) {
  if (file && !ui.els.analysis.hidden) ui.showError(message);
  else {
    ui.showPicker();
    ui.toast(message);
  }
}

async function run(file) {
  busy = true;
  ui.showLoading();
  try {
    const upload = await prepare(file);
    if (upload.size > MAX_BYTES) throw new Error("Fichier trop volumineux (maximum 10 Mo).");
    const data = await analyze(upload);
    ui.showResult(data);
    const thumb = await thumbnail(data.image);
    renderHistory(history.add({ query: data.query, confidence: data.confidence, google_url: data.google_url, thumb }));
  } catch (err) {
    ui.showError(err.message || "Une erreur est survenue.");
  } finally {
    busy = false;
  }
}

function renderHistory(items) {
  ui.renderHistory(items, (item) => {
    if (busy) return;
    ui.showPreview(item.thumb);
    ui.showResult({ ...item, image: item.thumb });
  });
}

function reset() {
  if (busy) return;
  lastFile = null;
  if (previewUrl) URL.revokeObjectURL(previewUrl);
  previewUrl = null;
  ui.showPicker();
}

// Sélection : appareil photo, galerie, zone de dépôt
document.getElementById("btn-camera").addEventListener("click", () => inputCamera.click());
document.getElementById("btn-browse").addEventListener("click", () => inputFile.click());
for (const input of [inputFile, inputCamera]) {
  input.addEventListener("change", () => {
    const [file] = input.files;
    input.value = "";
    if (file) handleFile(file);
  });
}
dropzone.addEventListener("click", () => inputFile.click());
dropzone.addEventListener("keydown", (e) => {
  if (e.key === "Enter" || e.key === " ") {
    e.preventDefault();
    inputFile.click();
  }
});

// Glisser-déposer (sur toute la page)
let dragDepth = 0;
window.addEventListener("dragenter", (e) => {
  e.preventDefault();
  dragDepth++;
  dropzone.classList.add("is-over");
});
window.addEventListener("dragleave", () => {
  if (--dragDepth <= 0) {
    dragDepth = 0;
    dropzone.classList.remove("is-over");
  }
});
window.addEventListener("dragover", (e) => e.preventDefault());
window.addEventListener("drop", (e) => {
  e.preventDefault();
  dragDepth = 0;
  dropzone.classList.remove("is-over");
  const file = e.dataTransfer?.files?.[0];
  if (file) handleFile(file);
});

// Collage depuis le presse-papiers
window.addEventListener("paste", (e) => {
  const item = [...(e.clipboardData?.items ?? [])].find((i) => i.kind === "file" && i.type.startsWith("image/"));
  const file = item?.getAsFile();
  if (file) {
    e.preventDefault();
    handleFile(file);
  }
});

// Actions du résultat
document.getElementById("btn-copy").addEventListener("click", async () => {
  const ok = await ui.copyText(ui.els.query.textContent);
  ui.toast(ok ? "Requête copiée" : "Copie impossible");
});
document.getElementById("btn-retry").addEventListener("click", () => lastFile && !busy && run(lastFile));
ui.els.btnNew.addEventListener("click", reset);
document.getElementById("btn-clear-history").addEventListener("click", () => {
  history.clear();
  renderHistory([]);
});

renderHistory(history.load());
