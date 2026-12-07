import csv
import json
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import GroupShuffleSplit, train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

DOSSIER = Path(__file__).resolve().parent
FICHIER_EN = DOSSIER / "data" / "SMSSpamCollection"
FICHIER_HAM_FR = DOSSIER / "data" / "ham_fr.csv"
DATA_FR = DOSSIER / "data" / "processed_fr"
MODELE_EN = DOSSIER / "modele" / "spam_model.joblib"
DOSSIER_FR = DOSSIER / "modele" / "fr"


def charger_en() -> pd.DataFrame:
    if not FICHIER_EN.exists():
        raise FileNotFoundError(f"Fichier EN introuvable : {FICHIER_EN}")
    return pd.read_csv(
        FICHIER_EN,
        sep="\t",
        header=None,
        names=["label", "texte"],
        quoting=csv.QUOTE_NONE,
        encoding="utf-8",
    )


def charger_split_fr(nom_fichier: str) -> pd.DataFrame:
    chemin = DATA_FR / nom_fichier
    if not chemin.exists():
        raise FileNotFoundError(
            f"Fichier FR introuvable : {chemin}. Lance d'abord `python ml/prepare_fr.py`."
        )
    return pd.read_csv(chemin, encoding="utf-8")


def charger_ham_fr() -> pd.DataFrame:
    if not FICHIER_HAM_FR.exists():
        return pd.DataFrame(columns=["label", "texte", "template_group"])
    df_ham = pd.read_csv(FICHIER_HAM_FR, encoding="utf-8")
    df_ham = df_ham.dropna(subset=["texte"]).copy()
    if "template_group" not in df_ham.columns:
        raise ValueError(
            "ham_fr.csv doit contenir template_group. "
            "Relancez `python ml/build_ham_fr.py`."
        )
    df_ham["label"] = "ham"
    df_ham["texte"] = df_ham["texte"].astype(str).str.strip()
    df_ham = df_ham[df_ham["texte"] != ""]
    return df_ham[["label", "texte", "template_group"]]


def separer_ham_fr(df_ham: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Sépare les SMS synthétiques par modèle de phrase, sans fuite entre jeux."""
    if df_ham.empty:
        colonnes = ["label", "texte", "template_group"]
        vide = pd.DataFrame(columns=colonnes)
        return vide.copy(), vide.copy(), vide.copy()

    if df_ham["template_group"].nunique() < 3:
        raise ValueError("Il faut au moins trois groupes de modèles pour séparer ham_fr.")

    split_test = GroupShuffleSplit(n_splits=1, test_size=0.15, random_state=42)
    train_val_idx, test_idx = next(
        split_test.split(df_ham, groups=df_ham["template_group"])
    )
    train_val = df_ham.iloc[train_val_idx].reset_index(drop=True)
    test = df_ham.iloc[test_idx].reset_index(drop=True)

    taille_val_relative = 0.15 / 0.85
    split_val = GroupShuffleSplit(
        n_splits=1, test_size=taille_val_relative, random_state=42
    )
    train_idx, val_idx = next(
        split_val.split(train_val, groups=train_val["template_group"])
    )
    train = train_val.iloc[train_idx].reset_index(drop=True)
    val = train_val.iloc[val_idx].reset_index(drop=True)
    return train, val, test


def trouver_meilleur_seuil(y_true, probas_spam: np.ndarray) -> tuple[float, float]:
    """Teste des seuils de 0.30 à 0.90 et retourne (seuil, f1_spam)."""
    meilleur_seuil = 0.50
    meilleur_f1 = -1.0
    for seuil in np.linspace(0.30, 0.90, 61):
        preds = np.where(probas_spam >= seuil, "spam", "ham")
        score = f1_score(y_true, preds, pos_label="spam", zero_division=0)
        if score > meilleur_f1:
            meilleur_f1 = score
            meilleur_seuil = float(seuil)
    return round(meilleur_seuil, 2), round(float(meilleur_f1), 4)


def evaluer_avec_seuil(y_true, probas_spam: np.ndarray, seuil: float) -> dict:
    y_pred = np.where(probas_spam >= seuil, "spam", "ham")
    return {
        "seuil_spam": seuil,
        "exactitude": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision_spam": round(
            float(precision_score(y_true, y_pred, pos_label="spam", zero_division=0)), 4
        ),
        "rappel_spam": round(
            float(recall_score(y_true, y_pred, pos_label="spam", zero_division=0)), 4
        ),
        "f1_spam": round(
            float(f1_score(y_true, y_pred, pos_label="spam", zero_division=0)), 4
        ),
    }


def main() -> None:
    df_en = charger_en()
    X_train_en, X_val_test_en, y_train_en, y_val_test_en = train_test_split(
        df_en["texte"],
        df_en["label"],
        test_size=0.3,
        random_state=42,
        stratify=df_en["label"],
    )
    X_val_en, X_test_en, y_val_en, y_test_en = train_test_split(
        X_val_test_en,
        y_val_test_en,
        test_size=0.5,
        random_state=42,
        stratify=y_val_test_en,
    )

    df_train_fr = charger_split_fr("train_fr.csv")
    df_val_fr = charger_split_fr("val_fr.csv")
    df_test_fr = charger_split_fr("test_fr.csv")

    df_ham_fr = charger_ham_fr()
    ham_train, ham_val, ham_test = separer_ham_fr(df_ham_fr)

    X_train = pd.concat(
        [
            X_train_en,
            df_train_fr["text_clean"],
            ham_train["texte"] if not ham_train.empty else pd.Series(dtype=str),
        ],
        ignore_index=True,
    )
    y_train = pd.concat(
        [
            y_train_en,
            df_train_fr["label"],
            ham_train["label"] if not ham_train.empty else pd.Series(dtype=str),
        ],
        ignore_index=True,
    )

    # Jeu de validation mixte (EN + FR) pour calibrer le seuil sans toucher au test
    X_val = pd.concat(
        [
            X_val_en,
            df_val_fr["text_clean"],
            ham_val["texte"] if not ham_val.empty else pd.Series(dtype=str),
        ],
        ignore_index=True,
    )
    y_val = pd.concat(
        [
            y_val_en,
            df_val_fr["label"],
            ham_val["label"] if not ham_val.empty else pd.Series(dtype=str),
        ],
        ignore_index=True,
    )

    # Test FR enrichi de ham_fr (si disponible) pour mesurer aussi les faux positifs FR
    X_test_fr = pd.concat(
        [
            df_test_fr["text_clean"],
            ham_test["texte"] if not ham_test.empty else pd.Series(dtype=str),
        ],
        ignore_index=True,
    )
    y_test_fr = pd.concat(
        [
            df_test_fr["label"],
            ham_test["label"] if not ham_test.empty else pd.Series(dtype=str),
        ],
        ignore_index=True,
    )

    DOSSIER_FR.mkdir(parents=True, exist_ok=True)

    candidats = {
        "Naive Bayes": Pipeline([
            ("tfidf", TfidfVectorizer(lowercase=True, ngram_range=(1, 2), min_df=2)),
            ("clf", MultinomialNB(alpha=0.1)),
        ]),
        "Régression logistique": Pipeline([
            ("tfidf", TfidfVectorizer(lowercase=True, ngram_range=(1, 2), min_df=2)),
            ("clf", LogisticRegression(max_iter=1000, class_weight="balanced")),
        ]),
    }

    meilleur_nom = None
    meilleur_modele = None
    meilleur_seuil = 0.50
    meilleur_val_f1 = -1.0

    for nom, pipeline in candidats.items():
        pipeline.fit(X_train, y_train)
        idx_spam = list(pipeline.classes_).index("spam")
        val_probas = pipeline.predict_proba(X_val)[:, idx_spam]
        seuil_opt, val_f1 = trouver_meilleur_seuil(y_val, val_probas)
        print(f"[Validation] {nom} -> seuil optimal={seuil_opt:.2f}, F1_val={val_f1:.4f}")
        if val_f1 > meilleur_val_f1:
            meilleur_val_f1 = val_f1
            meilleur_nom = nom
            meilleur_modele = pipeline
            meilleur_seuil = seuil_opt

    # Ré-entraînement sur train + val avec le seuil retenu
    X_full = pd.concat([X_train, X_val], ignore_index=True)
    y_full = pd.concat([y_train, y_val], ignore_index=True)
    meilleur_modele.fit(X_full, y_full)

    joblib.dump(meilleur_modele, DOSSIER_FR / "spam_model_fr.joblib")

    idx_spam = list(meilleur_modele.classes_).index("spam")
    probas_fr = meilleur_modele.predict_proba(X_test_fr)[:, idx_spam]
    probas_en = meilleur_modele.predict_proba(X_test_en)[:, idx_spam]

    modele_en = joblib.load(MODELE_EN)
    idx_spam_en = list(modele_en.classes_).index("spam")
    probas_modele_en_fr = modele_en.predict_proba(X_test_fr)[:, idx_spam_en]
    rapport_modele_en_fr = evaluer_avec_seuil(
        y_test_fr, probas_modele_en_fr, seuil=0.50
    )

    pred_fr = np.where(probas_fr >= meilleur_seuil, "spam", "ham")
    print(f"\n>>> Modèle retenu : {meilleur_nom} (seuil={meilleur_seuil:.2f})")
    print("\n--- Test FR (spams + ham_fr éventuels) ---")
    print(classification_report(y_test_fr, pred_fr, digits=3, zero_division=0))
    print(confusion_matrix(y_test_fr, pred_fr, labels=["ham", "spam"]))
    pred_en_fr = np.where(probas_modele_en_fr >= 0.50, "spam", "ham")
    print("\n--- Modèle anglais seul sur le même test FR (seuil=0.50) ---")
    print(classification_report(y_test_fr, pred_en_fr, digits=3, zero_division=0))
    print(confusion_matrix(y_test_fr, pred_en_fr, labels=["ham", "spam"]))

    rapport = {
        "algorithme_retenu": meilleur_nom,
        "seuil_spam": meilleur_seuil,
        "nb_ham_fr_utilises": len(df_ham_fr),
        "splits_ham_fr": {
            "train": len(ham_train),
            "validation": len(ham_val),
            "test": len(ham_test),
        },
        "date_entrainement": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "test_fr": evaluer_avec_seuil(y_test_fr, probas_fr, meilleur_seuil),
        "test_en": evaluer_avec_seuil(y_test_en, probas_en, meilleur_seuil),
    }
    (DOSSIER_FR / "metrics_fr.json").write_text(
        json.dumps(rapport, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    rapport_modele_en_fr.update(
        {
            "seuil_spam": 0.50,
            "modele_source": "ml/modele/spam_model.joblib",
            "jeu_evaluation": "test_fr.csv + ham_fr de groupes réservés",
            "nb_test_spam_fr": int((y_test_fr == "spam").sum()),
            "nb_test_ham_fr": int((y_test_fr == "ham").sum()),
        }
    )
    (DOSSIER_FR / "metrics_en_on_fr.json").write_text(
        json.dumps(rapport_modele_en_fr, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    exemples_fr = [
        "Alerte sécurité : votre compte bancaire est suspendu, cliquez ici pour vérifier.",
        "Salut, tu arrives à quelle heure pour le TD de réseaux cet après-midi ?",
        "Vous avez gagné un bon d'achat de 500 EUR, confirmez votre dossier rapidement.",
        "N'oublie pas de push ton code sur la branche avant ce soir.",
    ]
    print(f"\nMessages FR (seuil={meilleur_seuil:.2f}) :")
    for msg in exemples_fr:
        p = float(meilleur_modele.predict_proba([msg])[0][idx_spam])
        decision = "SPAM" if p >= meilleur_seuil else "HAM"
        print(f"  {p:6.1%} -> {decision:4s} | {msg}")


if __name__ == "__main__":
    main()
