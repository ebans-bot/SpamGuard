# Extension française de SpamGuard

L'écran d'analyse permet maintenant de choisir **Français** ou **English**. L'application transmet ce choix à `/api/analyser` dans le champ `langue` (`fr` ou `en`) ; l'API répond aussi avec `langue_modele` pour indiquer le modèle utilisé. Le modèle anglais reste sélectionné par défaut pour préserver le comportement antérieur. Les deux modèles sont chargés une seule fois au démarrage de l'API.

## Données et préparation

`ml/data/smsfr` est un CSV contenant 10 000 enregistrements logiques, dont 5 000 étiquetés `spam` et 5 000 `legitimate`. Plusieurs textes contiennent des retours à la ligne à l'intérieur de champs cités. `ml/prepare_fr.py` les lit comme des enregistrements CSV complets, normalise les textes, conserve les six catégories de spam prises en charge et écarte les 5 000 messages légitimes de catégorie `unknown` ainsi que les 250 messages `other_spam`.

Le corpus préparé contient 4 750 spams, découpés par `template_group` afin de garder chaque groupe dans un seul ensemble :

| Ensemble | Messages |
| --- | ---: |
| Entraînement | 3 376 |
| Validation | 689 |
| Test | 685 |

Les identifiants `synthetic-v11-*` et les formulations répétitives indiquent que ce corpus est synthétique. Les mesures ci-dessous décrivent ce jeu de données et ne prédisent pas à elles seules la performance sur des SMS réels.

## Messages légitimes synthétiques

`ml/build_ham_fr.py` génère 520 SMS légitimes français à partir de 18 modèles de phrases. Chaque ligne conserve son `template_group`. `ml/train_fr.py` répartit les groupes entiers entre entraînement, validation et test pour éviter qu'un même modèle de phrase se retrouve dans plusieurs ensembles.

| Ensemble `ham_fr` | Messages | Groupes de modèles |
| --- | ---: | ---: |
| Entraînement | 353 | séparés |
| Validation | 72 | séparés |
| Test | 95 | séparés |

Les formulations synthétiques couvrent peu de styles de communication. Les résultats sur `ham_fr` doivent donc être lus comme une vérification contrôlée, pas comme une mesure complète des faux positifs dans la vie réelle.

## Entraînement bilingue et résultats

Le script `ml/train_fr.py` compare Naive Bayes et la régression logistique sur une validation combinant les données anglaises et françaises. Il choisit le modèle et le seuil selon le F1 spam, puis réentraîne le pipeline retenu sur entraînement + validation. Les jeux de test restent séparés.

| Modèle | Seuil | Exactitude | Précision spam | Rappel spam | F1 spam |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bilingue sur le test FR (685 spam + 95 `ham` synthétiques) | 0,35 | 1,0000 | 1,0000 | 1,0000 | 1,0000 |
| Bilingue sur le test EN | 0,35 | 0,9892 | 0,9905 | 0,9286 | 0,9585 |
| Modèle anglais seul sur le même test FR | 0,50 | 0,6410 | 0,9765 | 0,6058 | 0,7477 |

La matrice de confusion du modèle bilingue sur le test FR est `[[95, 0], [0, 685]]`. Pour le modèle anglais seul évalué sur les mêmes 780 messages, elle est `[[85, 10], [270, 415]]` (lignes : vrai `ham`, vrai `spam` ; colonnes : prédit `ham`, prédit `spam`).

Les métriques enregistrées sont dans `ml/modele/fr/metrics_fr.json` et `ml/modele/fr/metrics_en_on_fr.json`. Le modèle bilingue est stocké dans `ml/modele/fr/spam_model_fr.joblib`. L'API emploie le seuil 0,50 pour le modèle anglais et le seuil 0,35 calibré pour le modèle français. Le choix de langue est mémorisé sur l'appareil. Le mode français est signalé comme expérimental dans l'interface, car les SMS français d'évaluation sont synthétiques.

### Exemples de prédiction avec les artefacts actuels

| SMS français | Modèle anglais (seuil 0,50) | Modèle bilingue (seuil 0,35) |
| --- | --- | --- |
| Alerte sécurité : votre compte bancaire est suspendu, cliquez ici pour vérifier. | 13,4 % — `ham` | 71,0 % — `spam` |
| Salut, tu arrives à quelle heure pour le TD de réseaux cet après-midi ? | — | 10,8 % — `ham` |
| Vous avez gagné un bon d'achat de 500 EUR, confirmez votre dossier rapidement. | — | 92,5 % — `spam` |
| N'oublie pas de push ton code sur la branche avant ce soir. | — | 19,9 % — `ham` |

## Reproduire l'expérimentation

Depuis la racine du dépôt, avec l'environnement Python activé :

```bash
python ml/build_ham_fr.py
python ml/prepare_fr.py
python ml/train_fr.py
```

Ces commandes régénèrent le corpus légitime synthétique, les partitions et les deux artefacts de métriques français. Elles ne modifient pas le modèle anglais de référence.
