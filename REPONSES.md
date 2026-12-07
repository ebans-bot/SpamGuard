# Réponses aux questions du TP

## 1. Modèle qui prédit toujours `ham`

Le jeu anglais comprend 4 827 messages `ham` sur 5 574. Un classifieur qui prédit toujours `ham` aurait donc une exactitude de `4 827 / 5 574`, soit environ **86,6 %**. Cette exactitude est trompeuse : le modèle ne détecterait aucun spam, son rappel spam serait de 0 %, et sa précision spam ne serait pas définie puisqu'il ne prédit jamais cette classe.

## 2. Erreur la plus grave pour un filtre anti-arnaque

Le faux négatif est le plus dangereux : un SMS frauduleux est alors présenté comme légitime et l'utilisateur peut suivre ses instructions. Le rappel de la classe `spam` doit donc être surveillé pour limiter les arnaques manquées. La précision reste importante afin de ne pas signaler à tort trop de messages légitimes.

## 3. Persistance de l'historique

Après fermeture complète puis réouverture de l'application, l'historique est vide. Il est conservé dans le `MutableLiveData` du singleton `AnalyseRepository`, donc uniquement en mémoire pendant la session du processus Android. Pour le conserver, il faut enregistrer les analyses dans une base persistante, par exemple Room/SQLite, puis les relire au démarrage et exposer les résultats via le dépôt.

## Test d'un SMS d'arnaque en français

Message testé : « Alerte sécurité : votre compte bancaire est suspendu, cliquez ici pour vérifier. » Le modèle anglais utilisé par l'API et l'application estime la probabilité de spam à **13,4 %** et le classe `ham` avec le seuil 0,50. C'est un faux négatif dans cet exemple et cela illustre la limite signalée dans le TD pour les messages en français. Le modèle bilingue expérimental, séparé de l'API principale, donne **71,0 %** au seuil 0,35 et le classe `spam`. Ces deux résultats sont produits par les artefacts locaux ; ils ne remplacent pas une évaluation sur un corpus français réel.
