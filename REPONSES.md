# REPONSES.md — TP SpamGuard 

## Partie A — Explorer l'API avant de coder

### 1. Test sur navigateur 
`GET https://spamguard.sikapal.org/api/sante` renvoie :
```json
{"statut":"ok"}
```

### 2. Documentation interactive
Documentation Swagger disponible sur : `https://spamguard.sikapal.org/docs`

### 3. Tableau des routes

| Méthode | URL | Corps envoyé (JSON) | Code HTTP reçu | Réponse (JSON) |
|---|---|---|---|---|
| GET | `/api/sante` | *(aucun)* | 200 | `{"statut":"ok"}` |
| GET | `/api/modele` | *(aucun)* | 200 | `{"algorithme":"Naive Bayes","exactitude":0.9874,"precision_spam":0.9927,"rappel_spam":0.9128,"f1_spam":0.951,"nb_entrainement":4459,"nb_test":1115,"date_entrainement":"2026-11-11 19:17"}` |
| POST | `/api/analyser` | `{"texte":"WINNER!! You have been selected to receive a prize. Call now!","langue":"en"}` | 200 | `{"spam":true,"label":"spam","probabilite_spam":0.9999}` |
| POST | `/api/analyser` (texte vide) | `{"texte":"","langue":"en"}` | 422 | `{"status":422,"message":"Le texte doit contenir entre 1 et 1000 caractères."}` |

### 4. Fichiers Android correspondants
- **Interface Java qui décrit les appels** : `network/ApiService.java` (interface Retrofit avec les annotations `@GET` / `@POST`).
- **Classe Java correspondant à la réponse de `/api/analyser`** : `model/ReponseAnalyse.java` (champs `spam`, `label`, `probabiliteSpam`, etc. mappés depuis le JSON).
- **Classe de la requête envoyée** : `model/RequeteAnalyse.java` (`texte`, `langue`).
- **Classe correspondant à `/api/modele`** : `model/InfosModele.java`.
- **Client Retrofit (URL de base)** : `network/RetrofitClient.java`.

---

## Partie B — Faire pointer l'app vers le serveur
![capture icone](captures/logo.png)

- **Ligne modifiée** : dans `app/build.gradle.kts`, la valeur par défaut de `API_BASE_URL` a été changée de `http://10.0.2.2:8001/` vers `https://spamguard.sikapal.org/`.
- **Nettoyage HTTP local** : suppression de `android:networkSecurityConfig` dans `AndroidManifest.xml`, suppression du fichier `res/xml/network_security_config.xml`, et suppression de la permission `ACCESS_LOCAL_NETWORK` (devenue inutile). La permission `INTERNET` est conservée.

---

## Partie C — Appel `/api/sante` (état du serveur)
![capture serveur connecté](captures/01_analyse_arnaque.png)
Implémentation réalisée en respectant MVVM :
- `model/EtatServeur.java` : modèle avec le champ `statut` et `getStatut()`.
- `network/ApiService.java` : méthode `@GET("api/sante") Call<EtatServeur> etatServeur()`.
- `data/AnalyseRepository.java` : méthode `verifierServeur(Rappel<EtatServeur>)` qui réutilise `executer(...)`.

![capture serveur analyse fiable](captures/02_analyse_fiable.png)
- `viewmodel/AnalyseViewModel.java` : `MutableLiveData<Resultat<EtatServeur>>`, getter `getEtatServeur()`, méthode `verifierServeur()` qui publie `CHARGEMENT` puis appelle le repository.
- `ui/MainActivity.java` : observe `getEtatServeur()`, met à jour la pastille (texte + couleur), vérifie au `onResume()` et au clic sur la pastille. Aucun appel Retrofit dans l'Activity.

---
![capture icone](captures/02_analyse_fiable.png)
## Partie D — Comprendre les erreurs réseau

### 1. Modification de `onFailure`
`onFailure` affiche désormais `throwable.getClass().getSimpleName() + " : " + throwable.getMessage()` et journalise l'erreur avec `Log.e("AnalyseRepository", "Echec reseau", throwable)`.


### 2. Tableau des erreurs provoquées
![écran en état de vérification](captures/vérification.png)
| # | Situation provoquée | Méthode appelée (`onResponse` ou `onFailure`) | Message / exception obtenue | Explication |
|---|---|---|---|---|
| 1 | Téléphone en mode avion | `onFailure` | `UnknownHostException : Unable to resolve host "spamguard.sikapal.org": No address associated with hostname` | Sans réseau, la résolution DNS échoue : aucune connexion HTTP n'est établie, donc Retrofit appelle `onFailure`. |
| 2 | Faute de frappe dans le nom de domaine | `onFailure` | `UnknownHostException : Unable to resolve host "spamguard.sikapall.org": No address associated with hostname` | Le nom de domaine n'existe pas, le DNS ne peut pas le résoudre ; l'échec survient avant toute réponse HTTP. |
| 3 | URL en `http://` au lieu de `https://` | `onFailure` | `IOException : CLEARTEXT communication to spamguard.sikapal.org not permitted by network security policy` | Android bloque par défaut le trafic HTTP en clair (sans configuration réseau dédiée) ; la requête est rejetée côté client. |
| 4 | Chemin erroné dans ApiService (`api/sant`) | `onResponse` | `Erreur 404` (corps : `{"detail":"Not Found"}`) | Le serveur est joignable mais la route n'existe pas : il renvoie une réponse HTTP 404, traitée dans `onResponse`. |
| 5 | Analyse d'un texte composé uniquement d'espaces, envoyé sans vérification côté app | `onResponse` | `Erreur 422` / message serveur : `"Le texte doit contenir entre 1 et 1000 caractères."` | Le serveur valide l'entrée et rejette la requête (422 Unprocessable Entity) ; c'est une réponse HTTP d'erreur, donc `onResponse`. |
![capture historique](captures/03_historique.png)
---

## Questions de compréhension

**Noms : EBANA DJATO OTHNIEL DESIRE
**CLASSE : ITT3-RC

1. **Pourquoi une seule ligne Java (configuration) a changé pour passer de l'API locale à l'API hébergée ?**  
   Parce que l'URL de base est centralisée dans `RetrofitClient` (via `BuildConfig.API_BASE_URL`). Le reste du code (modèles, repository, ViewModel, écrans) dépend de l'interface `ApiService` et des objets métier, pas de l'adresse du serveur. Retrofit se charge de construire les requêtes complètes à partir de la base URL : changer de serveur ne change ni le format JSON, ni les routes, ni la logique d'affichage.

2. **Pourquoi `10.0.2.2` fonctionnait dans l'émulateur, mais pas sur un vrai téléphone ?**  
   `10.0.2.2` est une adresse spéciale fournie par l'émulateur Android pour atteindre la machine hôte (le PC qui exécute l'émulateur). Sur un vrai téléphone, cette adresse ne pointe pas vers le PC : elle n'a pas de sens sur le réseau Wi-Fi/4G du téléphone. Pour joindre un serveur depuis un vrai téléphone, il faut une adresse accessible sur le réseau (IP publique/domaine), ici `https://spamguard.sikapal.org`.

3. **Différence entre un appel qui arrive dans `onFailure` et une réponse 404 ou 422 qui arrive dans `onResponse` ?**  
   `onFailure` est appelé quand la requête n'a pas pu aboutir à une réponse HTTP exploitable (pas de réseau, DNS impossible, timeout, erreur TLS/cleartext, etc.). `onResponse` est appelé dès que le serveur a répondu, même si le code HTTP indique une erreur (404, 422, 500...) : dans ce cas on inspecte `response.isSuccessful()` / `response.code()` pour traiter l'erreur.

4. **Pourquoi n'avez-vous plus besoin du fichier `network_security_config.xml` ?**  
   Ce fichier servait uniquement à autoriser le trafic HTTP en clair (`cleartext`) vers `10.0.2.2` pour le serveur local. L'API hébergée est exposée en HTTPS, ce qui est autorisé par défaut par Android. On supprime donc la configuration dérogatoire (et la référence dans le Manifest) en conservant uniquement la permission `INTERNET`.
