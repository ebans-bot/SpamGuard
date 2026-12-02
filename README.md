# Nom et classe des binomes
BALAWE NDIKWA BIENVENU ITT3-IR
EBANA DJATO OTHNIEL DESIRE ITT3-RC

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