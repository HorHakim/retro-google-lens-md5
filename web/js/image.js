export const MAX_BYTES = 10 * 1024 * 1024;
const MAX_SIDE = 1600;
const ALLOWED = ["image/jpeg", "image/png", "image/webp"];

/** Valide un fichier et renvoie un message d'erreur, ou null s'il est acceptable. */
export function validate(file) {
  if (!file) return "Aucun fichier sélectionné.";
  // Les photos iOS peuvent être en HEIC : le navigateur les convertit via le canvas (voir prepare()).
  const looksImage = file.type.startsWith("image/");
  if (!looksImage) return "Ce fichier n'est pas une image. Utilisez JPEG, PNG ou WebP.";
  if (file.type !== "" && !ALLOWED.includes(file.type) && !/hei[cf]/i.test(file.type)) {
    return "Format non supporté. Utilisez JPEG, PNG ou WebP.";
  }
  return null;
}

/**
 * Redimensionne et compresse l'image côté client (photos de smartphone lourdes).
 * Repli sur le fichier d'origine si le décodage échoue.
 */
export async function prepare(file) {
  try {
    const bitmap = await createImageBitmap(file, { imageOrientation: "from-image" });
    const scale = Math.min(1, MAX_SIDE / Math.max(bitmap.width, bitmap.height));
    const w = Math.round(bitmap.width * scale);
    const h = Math.round(bitmap.height * scale);
    const canvas = document.createElement("canvas");
    canvas.width = w;
    canvas.height = h;
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "#fff";
    ctx.fillRect(0, 0, w, h);
    ctx.drawImage(bitmap, 0, 0, w, h);
    bitmap.close?.();
    const blob = await new Promise((res) => canvas.toBlob(res, "image/jpeg", 0.85));
    if (blob && blob.size < file.size) return new File([blob], "photo.jpg", { type: "image/jpeg" });
    if (blob && !ALLOWED.includes(file.type)) return new File([blob], "photo.jpg", { type: "image/jpeg" });
  } catch {
    /* repli ci-dessous */
  }
  return file;
}

/** Miniature (data URI) pour l'historique. */
export function thumbnail(dataUri, side = 96) {
  return new Promise((resolve) => {
    const img = new Image();
    img.onload = () => {
      const s = Math.min(1, side / Math.max(img.width, img.height));
      const c = document.createElement("canvas");
      c.width = Math.round(img.width * s);
      c.height = Math.round(img.height * s);
      c.getContext("2d").drawImage(img, 0, 0, c.width, c.height);
      resolve(c.toDataURL("image/jpeg", 0.7));
    };
    img.onerror = () => resolve("");
    img.src = dataUri;
  });
}
