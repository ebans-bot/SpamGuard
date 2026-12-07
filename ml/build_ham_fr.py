"""Génère un dataset varié d'au moins 500 SMS légitimes (ham) en français dans ml/data/ham_fr.csv."""

import csv
import random
from pathlib import Path

DOSSIER = Path(__file__).resolve().parent
SORTIE_HAM_FR = DOSSIER / "data" / "ham_fr.csv"


def generer_ham_fr(nb_cible: int = 520, seed: int = 42) -> list[tuple[str, str]]:
    rng = random.Random(seed)

    prenoms = [
        "Alex", "Sarah", "Moussa", "Claire", "Lucas", "Inès", "Yann", "Fatou",
        "Marc", "Chloé", "Paul", "Nadia", "Kevin", "Aminata", "Théo", "Lea",
    ]
    lieux = [
        "la bibliothèque", "l'amphi A", "la cafétéria", "la gare", "le campus",
        "le laboratoire", "la salle de TD", "le marché", "la boulangerie", "le stade",
    ]
    matieres = [
        "réseaux", "bases de données", "algorithmique", "sécurité", "systèmes",
        "Linux", "Python", "routage", "protocoles", "architecture",
    ]
    heures = [
        "8h", "8h30", "9h", "10h", "10h15", "11h", "13h30", "14h", "15h",
        "16h30", "17h", "18h", "19h", "20h",
    ]
    jours = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "demain"]
    courses = ["du pain", "du riz", "des fruits", "de l'eau", "du café", "du lait"]
    taches = [
        "le rapport", "le TP", "la présentation", "le diaporama", "le script",
        "la maquette", "les notes", "l'exercice", "le compte rendu", "le dépôt git",
    ]

    modeles = [
        "Salut {prenom}, tu arrives à quelle heure pour le TD de {matiere} à {heure} ?",
        "Coucou {prenom}, on se retrouve devant {lieu} vers {heure} ?",
        "N'oublie pas de m'envoyer {tache} de {matiere} avant {heure} ce soir.",
        "Tu peux prendre {courses} en passant près de {lieu} stp ?",
        "Le cours de {matiere} de {jour} est décalé à {heure} en {lieu}.",
        "J'ai bien reçu ton message {prenom}, je regarde ça dès que j'ai fini.",
        "Désolé pour le retard, j'étais en réunion de travail sur {matiere}.",
        "Tu es dispo {jour} après {heure} pour réviser {matiere} ensemble ?",
        "Merci pour ton aide sur {tache}, tout fonctionne maintenant.",
        "Je suis dans le bus, j'arrive à {lieu} dans une dizaine de minutes.",
        "Est-ce que quelqu'un a noté les consignes pour {tache} ?",
        "Bonne soirée {prenom}, à {jour} à {heure} !",
        "Il pleut beaucoup ici, prends un parapluie si tu sors vers {lieu}.",
        "On mange ensemble à {heure} à {lieu} ou tu rentres direct ?",
        "J'ai poussé les modifs sur la branche, tu peux tester quand tu veux.",
        "Rappelle-moi quand tu as cinq minutes pour {tache}.",
        "Le wifi coupe un peu dans {lieu}, je te réponds plus tard.",
        "Super séance aujourd'hui en {matiere}, c'était bien clair.",
    ]

    messages_uniques: dict[str, str] = {}
    securite_iterations = 0

    while len(messages_uniques) < nb_cible and securite_iterations < nb_cible * 25:
        securite_iterations += 1
        modele_id = rng.randrange(len(modeles))
        modele = modeles[modele_id]
        phrase = modele.format(
            prenom=rng.choice(prenoms),
            lieu=rng.choice(lieux),
            matiere=rng.choice(matieres),
            heure=rng.choice(heures),
            jour=rng.choice(jours),
            courses=rng.choice(courses),
            tache=rng.choice(taches),
        )

        # Variantes réalistes de style SMS (casse / ponctuation)
        variante = rng.random()
        if variante < 0.25:
            phrase = phrase.lower()
        elif variante < 0.45:
            phrase = phrase.rstrip(".!?")

        messages_uniques.setdefault(phrase, f"ham_template_{modele_id:02d}")

    return sorted(messages_uniques.items())


def main() -> None:
    SORTIE_HAM_FR.parent.mkdir(parents=True, exist_ok=True)
    messages = generer_ham_fr(nb_cible=520, seed=42)

    with SORTIE_HAM_FR.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["label", "texte", "lang", "source", "template_group"])
        for msg, template_group in messages:
            writer.writerow(
                ["ham", msg, "fr", "synthetic_fr_legitimate", template_group]
            )

    print(f"{len(messages)} messages 'ham' FR écrits dans {SORTIE_HAM_FR}")


if __name__ == "__main__":
    main()
