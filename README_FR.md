# SpamGuard — Détection de spam SMS (`EN` & `FR`)

## Vue d'ensemble et séparation des modèles

**SpamGuard** repose sur une classification binaire (`ham` / `spam`) construite autour de pipelines `scikit-learn` (`TfidfVectorizer` en unigrammes/bigrammes + classifieur supervisé).

Pour répondre au besoin de détection en français tout en préservant l'existant :

* **Flux de référence (`EN`) :** `ml/modele/spam_model.joblib` et `ml/modele/metrics.json` restent intacts.
* **Flux bonus (`EN` + `FR`) :** les scripts dédiés (`ml/prepare_fr.py`, `ml/build_ham_fr.py`, `ml/train_fr.py`) et les artefacts (`ml/modele/fr/spam_model_fr.joblib`, `ml/modele/fr/metrics_fr.json`) sont isolés dans un espace dédié.

## Comparatif détaillé des approches

### 1. Tableau comparatif global

| Critère / Approche | Modèle EN seul (`spam_model.joblib`) | Mixte initial (`EN` + `smsfr` sans `ham` FR) | Mixte enrichi (`EN` + `smsfr` + `ham_fr.csv`) |
| --- | --- | --- | --- |
| **Données d'entraînement** | `SMSSpamCollection` (`ham` + `spam` EN) | `SMSSpamCollection` + `smsfr` (`spam` FR uniquement) | `SMSSpamCollection` + `smsfr` + `ham_fr.csv` (520 `ham` FR) |
| **Rappel `spam` sur `test_fr**` | **0.545** (`373 / 685` détectés, `312` manqués) | **1.000** (`685 / 685` détectés) | **1.000** (`685 / 685` détectés) |
| **Comportement sur `ham` FR** | Non calibré pour le français | **Biais fort vers `spam**` (`> 90 %` sur des SMS normaux) | **Corrigé** (`5.4 %` et `21.0 %` sur les exemples de test) |
| **Algorithme retenu (FR)** | — (modèle EN existant) | Régression logistique (`F1_EN = 0.8922`) | Régression logistique (`F1_val = 0.9893`) |
| **Seuil de décision** | `0.50` (standard `.predict()`) | `0.50` (standard `.predict()`) | `0.30` (calibré sur validation, à surveiller) |
| **Risque principal** | Manque près de la moitié des arnaques FR | Faux positifs élevés sur SMS légitimes FR | Faux positifs potentiels sur SMS courts / hors gabarit |

### 2. Analyse des trois étapes

#### Étape A — Limite du modèle EN seul sur le français

* Évalué sur les **685** spams français de `test_fr.csv`, le modèle anglais obtient une **accuracy de 0.545** et un **rappel de 0.545** (`[[0, 0], [312, 373]]`).
* **Conclusion :** un modèle entraîné uniquement sur l'anglais ne couvre pas suffisamment le vocabulaire et les tournures d'arnaques en français.

#### Étape B — Entraînement mixte (`EN` + `smsfr`) sans `ham` en français

* L'ajout des spams de `smsfr` fait passer le rappel sur `test_fr` à **1.000** (`685 / 685`) et permet à la **Régression logistique** d'atteindre **0.8922** de `F1_EN` (contre **0.7642** pour `Naive Bayes`).
* **Limite observée :** comme `smsfr` ne contient aucun SMS légitime (`ham`) en français, le modèle associe facilement des mots français courants à `spam` (ex. *"Salut, tu arrives à quelle heure pour le TD de réseaux cet après-midi ?"* à **93.1%** `spam`).

#### Étape C — Entraînement mixte enrichi avec `ham_fr.csv` (520 SMS légitimes FR)

* L'ajout de `ml/data/ham_fr.csv` (**520** messages légitimes français générés via `ml/build_ham_fr.py`) rééquilibre l'apprentissage bilingue.
* Sur les messages de vérification :
* *"Alerte sécurité : votre compte bancaire est suspendu, cliquez ici pour vérifier."* → **68.5% (`SPAM`)**
* *"Vous avez gagné un bon d'achat de 500 EUR, confirmez votre dossier rapidement."* → **92.9% (`SPAM`)**
* *"Salut, tu arrives à quelle heure pour le TD de réseaux cet après-midi ?"* → **5.4% (`HAM`)**
* *"N'oublie pas de push ton code sur la branche avant ce soir."* → **21.0% (`HAM`)**
* Sur le test FR enrichi (**78 `ham` + 685 `spam` = 763 messages**), la matrice de confusion est `[[78, 0], [0, 685]]`.


## Architecture et commandes d'exécution

SpamGuard/
└── ml/
    ├── train.py                     # Entraînement de référence (EN)
    ├── prepare_fr.py                # Nettoyage & splits par template_group (train/val/test_fr.csv)
    ├── build_ham_fr.py              # Génération de 520 SMS légitimes FR (ham_fr.csv)
    ├── train_fr.py                  # Entraînement mixte EN+FR, seuil & évaluation comparative
    ├── data/
    │   ├── SMSSpamCollection
    │   ├── smsfr
    │   ├── ham_fr.csv
    │   └── processed_fr/
    │       ├── train_fr.csv
    │       ├── val_fr.csv
    │       └── test_fr.csv
    └── modele/
        ├── spam_model.joblib        # Modèle EN de référence
        ├── metrics.json
        └── fr/
            ├── spam_model_fr.joblib # Modèle mixte EN + FR retenu
            └── metrics_fr.json

Commandes depuis la racine du projet (`SpamGuard`) :

python ml/prepare_fr.py
python ml/build_ham_fr.py
python ml/train_fr.py

## Remarques méthodologiques et limites

> **1. Seuil calibré à `0.30` à surveiller en production :** La recherche de seuil sur la validation a retenu `0.30`. Bien que les résultats soient propres sur le jeu de test actuel, un seuil bas peut provoquer des faux positifs sur des SMS français très courts ou formulés différemment des modèles de `build_ham_fr.py`. Lors de l'intégration dans `api/main.py`, il est conseillé de comparer ce seuil à une plage `0.50`–`0.75` sur des messages réels.

> **2. Asymétrie volumétrique `spam` FR / `ham` FR :** Le corpus `smsfr` comporte ~4 065 spams français contre 520 `ham` français dans `ham_fr.csv`. Ce déséquilibre reste un point d'attention pour la précision sur les messages légitimes en français.

> **3. Nature synthétique actuelle de `ham_fr.csv` :** Les 520 messages de `ham_fr.csv` sont générés de manière structurée (`synthetic_fr_legitimate`). Intégrer progressivement des SMS légitimes authentiques (issus de corpus francophones publics comme `88milSMS` ou de cas d'usage réels) améliorera la généralisation hors gabarit.

> **4. Intégration API (`api/main.py`) :** Charger `ml/modele/fr/spam_model_fr.joblib` et `seuil_spam` (`ml/modele/fr/metrics_fr.json`) de façon optionnelle ou dédiée permet d'exposer la détection `EN + FR` sans altérer le comportement du modèle anglais existant.