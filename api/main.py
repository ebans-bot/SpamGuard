import json
from pathlib import Path
from typing import Annotated, Literal

import joblib
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, StringConstraints

# Chargement du modèle et des métriques UNE seule fois au démarrage du serveur
DOSSIER_MODELE = Path(__file__).resolve().parent.parent / "ml" / "modele"
metriques = json.loads((DOSSIER_MODELE / "metrics.json").read_text(encoding="utf-8"))
metriques_fr = json.loads(
    (DOSSIER_MODELE / "fr" / "metrics_fr.json").read_text(encoding="utf-8")
)


def charger_modele(chemin: Path, seuil: float) -> dict:
    modele_charge = joblib.load(chemin)
    return {
        "modele": modele_charge,
        "index_spam": list(modele_charge.classes_).index("spam"),
        "seuil_spam": seuil,
    }


# Les deux modèles sont chargés une fois au démarrage de l'API.
modeles = {
    "en": charger_modele(DOSSIER_MODELE / "spam_model.joblib", 0.5),
    "fr": charger_modele(
        DOSSIER_MODELE / "fr" / "spam_model_fr.joblib",
        float(metriques_fr["seuil_spam"]),
    ),
}

app = FastAPI(
    title="SpamGuard API",
    version="1.0",
    description="Détection de SMS frauduleux (TP Sup'Ptic)",
)


class RequeteAnalyse(BaseModel):
    texte: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=1000),
    ]
    langue: Literal["fr", "en"] = "en"


class ReponseAnalyse(BaseModel):
    spam: bool
    label: str
    probabilite_spam: float
    langue_modele: Literal["fr", "en"]


@app.exception_handler(RequestValidationError)
async def erreur_validation(request: Request, exc: RequestValidationError):
    erreur_langue = any(
        "langue" in erreur.get("loc", ())
        for erreur in exc.errors()
    )
    message = (
        "La langue doit être 'fr' ou 'en'."
        if erreur_langue
        else "Le texte doit contenir entre 1 et 1000 caractères."
    )
    return JSONResponse(
        status_code=422,
        content={
            "status": 422,
            "message": message,
        },
    )


@app.get("/api/sante")
def sante():
    return {"statut": "ok"}


@app.get("/api/modele")
def infos_modele():
    return metriques


@app.post("/api/analyser", response_model=ReponseAnalyse)
def analyser(requete: RequeteAnalyse):
    configuration = modeles[requete.langue]
    p_spam = float(
        configuration["modele"].predict_proba([requete.texte])[0][
            configuration["index_spam"]
        ]
    )
    est_spam = p_spam >= configuration["seuil_spam"]
    return ReponseAnalyse(
        spam=est_spam,
        label="spam" if est_spam else "ham",
        probabilite_spam=round(p_spam, 4),
        langue_modele=requete.langue,
    )
