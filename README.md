# Nom et classe des binomes
BALAWE NDIKWA BIENVENU ITT3-IR (Etudiant A)
EBANA DJATO OTHNIEL DESIRE ITT3-RC (Etudiant B)

# SpamGuard

SpamGuard est un projet de détection de SMS frauduleux réalisé dans le cadre des travaux dirigés de développement des services et applications mobiles à SUP'PTIC.

## 1. Objectif

L'objectif est de détecter automatiquement les SMS frauduleux à partir de leur contenu textuel, en utilisant des techniques de Machine Learning.

## 2. Dataset

Le modèle est entraîné à partir du dataset SMS Spam Collection.

- Nombre total de messages : 5 574
- Messages légitimes (`ham`) : 86,6 %
- Messages frauduleux (`spam`) : 13,4 %
- Langue principale : anglais

Source : Almeida, T. & Hidalgo, J. (2011), SMS Spam Collection, UCI Machine Learning Repository.

## 3. Méthodologie

Les étapes du traitement sont les suivantes :

1. Chargement et exploration du dataset.
2. Séparation des données en deux ensembles : 80 % pour l'entraînement et 20 % pour le test.
3. Transformation des SMS en vecteurs numériques avec TF-IDF.
4. Entraînement de deux modèles :
   - Multinomial Naive Bayes ;
   - Régression logistique.
5. Évaluation et comparaison des modèles.
6. Sélection du modèle ayant le meilleur F1-score pour la classe `spam`.

## 4. Résultats de l'évaluation

| Indicateur | Naive Bayes | Régression logistique |
|---|---:|---:|
| Exactitude | 98,74 % | 98,30 % |
| Précision spam | 99,27 % | 93,90 % |
| Rappel spam | 91,28 % | 93,30 % |
| F1-score spam | 95,10 % | 93,60 % |

### Matrices de confusion

**Naive Bayes**

```text
[[965   1]
 [ 13 136]]
```

**Régression logistique**

```text
[[957   9]
 [ 10 139]]
```

## 5. Modèle retenu

Le modèle retenu est **Multinomial Naive Bayes**, car il obtient le meilleur F1-score pour la classe `spam`, avec une valeur de 95,10 %.

Le modèle entraîné est sauvegardé dans :

`ml/modele/spam_model.joblib`

Les métriques sont sauvegardées dans :

`ml/modele/metrics.json`

## 6. Tests de prédiction

| Message | Probabilité de spam |
|---|---:|
| WINNER!! You have won a 1000 cash prize. Call 09061701461 now to claim. | 100,0 % |
| Hey, are we still meeting at the library at 5pm? | 0,0 % |
| URGENT: your account is blocked. Send your PIN to unlock it. | 79,0 % |
| Can you buy some bread on your way home please | 0,1 % |

Les deux messages frauduleux obtiennent des probabilités de spam nettement supérieures à celles des deux messages légitimes.

## 7. Questions d'analyse

### 7.1. Quelle serait l'exactitude d'un modèle qui répond toujours `ham` ?

Un modèle qui classe systématiquement tous les messages comme légitimes aurait une exactitude d'environ 86,6 %, puisque cette proportion représente les messages `ham` du dataset.

L'exactitude seule est donc trompeuse : un tel modèle semblerait relativement performant alors qu'il ne détecterait absolument aucun spam. Il faut également examiner la précision, le rappel et le F1-score de la classe `spam`.

### 7.2. Quelle erreur est la plus grave pour un filtre anti-arnaque ?

Le faux négatif est particulièrement grave : il correspond à une arnaque classée comme message légitime. L'utilisateur risque alors de faire confiance à un message frauduleux.

Le rappel de la classe `spam` doit donc être surveillé en priorité afin de limiter les arnaques non détectées. La précision reste également importante pour éviter de bloquer abusivement les messages légitimes.

## 8. Limites

Le dataset utilisé est principalement constitué de SMS en anglais. Le modèle peut donc être moins performant sur les SMS frauduleux rédigés en français. Une amélioration future pourrait consister à intégrer des exemples de messages francophones dans les données d'entraînement.

## 9. Installer et lancer le projet

Depuis la racine du dépôt, créer et activer l'environnement Python :

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Le modèle et ses métriques sont déjà présents dans `ml/modele/`. Pour les régénérer à partir du dataset :

```powershell
python ml/train.py
```

Lancer l'API dans un terminal séparé :

```powershell
cd api
uvicorn main:app --reload --host 0.0.0.0 --port 8001
```

La documentation interactive est disponible à `http://localhost:8001/docs`. Dans Android Studio, ouvrir le dossier `android/`, démarrer un émulateur Android et lancer l'application. L'émulateur utilise `10.0.2.2` pour joindre le PC hôte. Sur Android 17 (API 37), l'application demande l'autorisation d'accès au réseau local au premier appel à l'API. L'URL Android vaut par défaut `http://10.0.2.2:8001/` ; elle peut être remplacée à la compilation avec `-PspamguardApiBaseUrl=http://10.0.2.2:PORT/`. Sur un téléphone réel, utiliser l'IP locale du PC dans cette propriété et autoriser cet hôte dans `network_security_config.xml` pour le développement en HTTP.

## 10. Extension française

Les scripts et limites de l'expérimentation bilingue sont décrits dans [README_FR.md](README_FR.md). L'écran d'analyse permet de choisir le modèle anglais ou le modèle bilingue expérimental.

## 11. Captures de l'application

Captures réalisées sur un émulateur Android 17 après connexion à l'API locale :

| Écran | Capture |
|---|---|
| Analyse d'un SMS classé comme arnaque | ![Résultat arnaque](captures/01_analyse_arnaque.png) |
| Analyse d'un SMS classé comme fiable | ![Résultat fiable](captures/02_analyse_fiable.png) |
| Historique des deux analyses | ![Historique](captures/03_historique.png) |
| Informations et métriques du modèle | ![Modèle](captures/04_modele.png) |


## Questions de compréhension (Partie finale)
Voir REPONSES.md (section Questions de compréhension). **Noms :** [À compléter].

