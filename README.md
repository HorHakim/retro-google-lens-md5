# Retro Google Lens

Prenez une photo (ou importez une image) : un VLM (Groq) génère la requête Google la plus précise, avec un score de confiance et le lien de recherche. Backend FastAPI + front-end JS vanilla (sans build), pensé pour smartphone.

## Installation

```bash
python -m venv env && source env/bin/activate
pip install -r requirements.txt
cp .env.example .env   # puis renseigner GROQ_API_KEY
```

## Configuration (`.env`)

| Variable | Défaut | Rôle |
|---|---|---|
| `GROQ_API_KEY` | — | Clé API Groq (obligatoire) |
| `MAX_UPLOAD_MB` | `10` | Taille max d'un upload |
| `MAX_IMAGE_SIDE` | `1600` | Côté max (px) de l'image envoyée au VLM |
| `VLM_TIMEOUT_S` | `30` | Timeout de l'appel VLM |
| `CORS_ORIGINS` | `http://localhost:8000,http://127.0.0.1:8000` | Origines CORS (dev) |

## Lancement (depuis la racine du dépôt)

```bash
uvicorn api.main:app --port 8000
```

Puis ouvrir http://localhost:8000. Le lancement doit se faire depuis la racine : le pipeline lit `prompt_agent/vlm_prompt.txt` en chemin relatif.

## API

- `GET /api/health` → `{"status": "ok"}`
- `POST /api/analyze` — `multipart/form-data`, champ `file` (JPEG, PNG, WebP)

  ```json
  { "query": "souris ordinateur filaire gris", "confidence": 0.55,
    "google_url": "https://www.google.com/search?q=...", "image": "data:image/jpeg;base64,..." }
  ```

  Erreurs : `{"detail": "..."}` avec les codes `400` (fichier absent/illisible), `413` (trop gros), `415` (format non supporté), `502` (échec VLM), `504` (timeout), `500`.
- Documentation interactive : `/api/docs`.

## Tests

```bash
pytest
```
Le VLM est mocké : aucun appel réseau.

## Déploiement sur Railway

1. Créer un projet depuis ce dépôt (le `Procfile` définit la commande de démarrage).
2. Ajouter la variable `GROQ_API_KEY` dans l'onglet *Variables* (le `.env` n'est pas versionné).
3. Healthcheck : `/api/health`. Railway fournit le HTTPS et la variable `PORT`.

Note : l'URL publique consomme votre quota Groq ; pensez à ajouter une limitation de débit si besoin.

## Structure

```
agent.py, backend.py, prompt_agent/   pipeline existant (inchangé)
api/                                  FastAPI (routes, adaptateur, schémas, erreurs)
web/                                  front-end statique (HTML/CSS/modules ES)
tests/                                tests pytest
```
