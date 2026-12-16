/** Envoie l'image à l'API. Lève une Error au message lisible en cas d'échec. */
export async function analyze(file, { signal } = {}) {
  const form = new FormData();
  form.append("file", file, file.name || "photo.jpg");
  let res;
  try {
    res = await fetch("/api/analyze", { method: "POST", body: form, signal });
  } catch (err) {
    if (err.name === "AbortError") throw err;
    throw new Error("Connexion impossible. Vérifiez votre réseau et réessayez.");
  }
  let body = null;
  try {
    body = await res.json();
  } catch {
    /* corps non JSON */
  }
  if (!res.ok) {
    throw new Error(typeof body?.detail === "string" ? body.detail : `Erreur serveur (${res.status}).`);
  }
  return body;
}
