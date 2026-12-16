class ApiError(Exception):
    """Erreur métier convertie en réponse `{"detail": ...}`."""

    status_code = 500
    message = "Erreur interne du serveur."

    def __init__(self, message: str | None = None) -> None:
        super().__init__(message or self.message)
        self.detail = message or self.message


class MissingFile(ApiError):
    status_code = 400
    message = "Aucun fichier reçu (champ « file » attendu)."


class InvalidImage(ApiError):
    status_code = 400
    message = "Image illisible ou corrompue."


class FileTooLarge(ApiError):
    status_code = 413
    message = "Fichier trop volumineux."


class UnsupportedType(ApiError):
    status_code = 415
    message = "Format non supporté : utilisez JPEG, PNG ou WebP."


class VlmFailure(ApiError):
    status_code = 502
    message = "Le service d'analyse a échoué. Réessayez dans un instant."


class VlmTimeout(ApiError):
    status_code = 504
    message = "L'analyse a pris trop de temps. Réessayez."
