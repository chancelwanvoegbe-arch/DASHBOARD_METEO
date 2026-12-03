# Dashboard météo — MVC simple avec Flask

Ce projet lit `data/meteo.csv`, conserve la méthode de nettoyage originale, puis affiche cinq graphiques, des statistiques et des interprétations. Le code reste organisé en trois parties : **Model = `model.py`**, **Controller = `app.py`**, **View = templates HTML**. Il n'utilise ni lambda, ni Blueprint, ni base de données, ni JavaScript.

## 1. Analyse du projet de départ

La version initiale enregistrée dans Git regroupait dans `app.py` les routes Flask, le nettoyage Pandas et les graphiques. Les vues HTML étaient déjà séparées.

Au début de cette modification, l'extraction vers `model.py` était commencée, mais pas terminée :

- `lire_donnees()` et `generer_graphiques()` étaient mal indentées : le module ne pouvait pas être importé.
- `/dashboard` affichait toujours les mêmes cinq images, sans filtre.
- `/clean` envoyait `nb_l`, mais le HTML affichait `nb` : le nombre de lignes était invisible.
- Les pages étaient très simples, sans statistiques ni interprétations.
- L'ancien `Readme.md` décrivait plusieurs modules et un Blueprint qui ne correspondaient pas au code présent.

## 2. Architecture avant

```text
DASHBOARD_METEO/
├── app.py                 Routes + nettoyage + génération des graphiques
├── data/meteo.csv
├── static/plots/           Cinq images PNG
└── templates/             Pages HTML
```

```mermaid
flowchart TD
    N[Navigateur] -->|Requête HTTP| A[app.py : routes, nettoyage et graphiques]
    A -->|Lecture| D[(data/meteo.csv)]
    A -->|Sauvegarde| P[static/plots : images PNG]
    A -->|render_template| V[templates HTML]
    V -->|HTML rendu par Flask| N
    N -->|Demande les images à Flask| P
```

### Diagramme de séquence avant

```mermaid
sequenceDiagram
    actor U as Utilisateur
    participant N as Navigateur
    participant A as app.py / Flask
    participant D as meteo.csv
    participant P as static/plots
    participant V as dashboard.html
    U->>N: Ouvrir le dashboard
    N->>A: GET /dashboard
    A->>D: Lire le CSV
    D-->>A: Données brutes
    A->>A: Nettoyer les données
    A->>A: Construire les cinq graphiques
    A->>P: Enregistrer les cinq PNG
    A->>V: render_template sans sélection
    V-->>A: HTML rendu
    A-->>N: Réponse HTML
    loop Pour chaque graphique
        N->>A: GET /static/plots/...png
        A->>P: Lire le PNG
        P-->>A: Image
        A-->>N: Réponse PNG
    end
    N-->>U: Afficher les cinq graphiques
```

## 3. Architecture après

```text
DASHBOARD_METEO/
├── app.py                 Controller : routes et coordination
├── model.py               Model : lecture, nettoyage, filtre, calculs et graphiques
├── data/meteo.csv          Source originale
├── templates/             View
│   ├── base.html           Structure commune et navigation
│   ├── index.html          Accueil
│   ├── data.html           Données brutes
│   ├── clean.html          Données nettoyées
│   └── dashboard.html      Filtre, statistiques et cinq graphiques
├── static/
│   ├── css/style.css       Présentation des pages
│   └── plots/
│       ├── toutes/         Cinq graphiques de toutes les villes
│       └── ville_0/ ...    Cinq graphiques par ville, générés à la demande
├── requirements.txt
└── README.md
```

```mermaid
flowchart TD
    N[Navigateur] -->|GET /dashboard?ville=Fes| C[Controller : app.py]
    C -->|Appels de fonctions| M[Model : model.py]
    M -->|Lecture| D[(data/meteo.csv)]
    M -->|Génération| P[static/plots : PNG par sélection]
    M -->|Données, statistiques, textes et chemins PNG| C
    C -->|render_template| V[View : templates HTML]
    V -->|HTML rendu par Flask| N
    N -->|Requêtes des PNG et CSS| F[Flask : fichiers statiques]
    P --> F
    S[static/css/style.css] --> F
    F -->|Images et CSS| N
```

Dans ce MVC pédagogique, les calculs et la production des graphiques sont dans le Model. Les templates affichent les images et les résultats. Le Controller reçoit les choix de l'utilisateur et appelle les bonnes fonctions. Les fonctions Python communiquent directement : ce ne sont pas des appels réseau.

### Diagramme de séquence après : filtrer par ville

```mermaid
sequenceDiagram
    actor U as Utilisateur
    participant N as Navigateur
    participant C as app.py / Flask
    participant M as model.py
    participant D as meteo.csv
    participant P as static/plots
    participant V as dashboard.html + base.html
    U->>N: Choisir Fes, puis Appliquer
    N->>C: GET /dashboard?ville=Fes
    C->>M: nettoyer()
    M->>D: pd.read_csv()
    D-->>M: Toutes les données brutes
    M->>M: Appliquer le nettoyage original
    M-->>C: DataFrame nettoyé
    C->>C: Lister les villes et vérifier le choix
    alt Ville inconnue
        C->>V: Préparer le message d'erreur
        V-->>C: HTML
        C-->>N: Réponse HTTP 400
    else Ville valide ou toutes les villes
        C->>M: filtrer_par_ville(df, ville)
        M-->>C: Copie du DataFrame sélectionné
        C->>M: calculer_statistiques(donnees)
        M-->>C: Dictionnaire de statistiques
        C->>M: interpreter_donnees(donnees)
        M-->>C: Dictionnaire de cinq explications
        C->>M: generer_graphiques(donnees, dossier)
        M->>P: Enregistrer cinq PNG
        M-->>C: Dictionnaire des chemins des images
        C->>V: render_template avec les résultats
        V-->>C: HTML rendu
        C-->>N: Réponse HTTP 200
        loop Pour chacun des cinq PNG
            N->>C: GET /static/plots/...png?v=...
            C->>P: Lire l'image
            P-->>C: PNG
            C-->>N: Réponse PNG
        end
        N-->>U: Afficher la sélection et ses résultats
    end
```

## 4. Chaque modification, en français simple

### `model.py` : le travail sur les données

**`nettoyer()` est conservée à l'identique.** Elle lit toujours directement le CSV. Les conversions, l'ordre des opérations, la suppression des doublons, l'interpolation et les médianes n'ont pas été changés.

La fonction convertit les colonnes, supprime les dates manquantes et les doublons, interpole les températures manquantes, puis complète l'humidité, le vent et la pluie avec leur médiane respective. La médiane est la valeur du milieu d'une série triée.

Attention à ce que fait réellement ce code : le nettoyage s'applique au fichier entier, **avant le filtre**. L'interpolation suit l'ordre des lignes, même si deux lignes voisines concernent des villes différentes. Les médianes sont globales. Cette méthode est conservée à ta demande. `pd.to_datetime()` et certaines conversions numériques gardent leur comportement original : des textes invalides peuvent provoquer une erreur. Le projet suppose le même format CSV que celui fourni.

**`lire_donnees()`** est remise au bon niveau d'indentation. Elle lit le CSV sans nettoyage pour la page `/data`.

**`filtrer_par_ville(df, ville)`** est ajoutée. Si une ville est choisie, `df[df['ville'] == ville]` garde ses lignes. Si le choix est vide, elle garde toutes les lignes. `.copy()` fournit une copie pour éviter de modifier le tableau reçu.

**`calculer_statistiques(df)`** est ajoutée. Elle renvoie un dictionnaire avec le nombre d'observations, la période, la température moyenne, le minimum, le maximum, la pluie totale, l'humidité moyenne et le vent moyen. `mean()` calcule une moyenne, `sum()` un total, `min()` et `max()` les extrêmes. Les valeurs affichées sont arrondies à une décimale.

**`interpreter_donnees(df)`** est ajoutée. Elle transforme quelques résultats en phrases : mois le plus chaud en moyenne, mois avec le plus de pluie, médiane des températures, mois le plus variable et corrélation température-humidité. Les conditions `if / elif / else` suffisent. Les seuils de corrélation sont des repères pédagogiques : valeur absolue inférieure à 0,3 = faible ; inférieure à 0,7 = modérée ; sinon forte. Ce ne sont pas des tests de significativité statistique.

**`generer_graphiques(df, dossier)`** conserve les cinq types de graphiques originaux : courbe, barres, histogramme, boxplot et heatmap. Les changements sont les suivants :

- Elle reçoit les données déjà filtrées : les cinq graphiques suivent donc le même choix.
- Elle travaille sur une copie pour ne pas ajouter `mois` au tableau utilisé ailleurs.
- La courbe est triée par date et dessine une ligne par ville avec une boucle `for`. Cela évite de relier entre elles les températures de villes différentes.
- Les mois portent l'année (`2025-01`, par exemple) pour ne pas mélanger janvier de plusieurs années.
- Les titres sont en français, les axes indiquent les unités et `tight_layout()` ajuste les marges.
- La heatmap garde une échelle de -1 à 1 pour faciliter les comparaisons entre villes.
- `mkdir()` crée le dossier des PNG si nécessaire ; `plt.close()` libère chaque figure.
- La fonction renvoie les chemins des cinq images pour que le Controller les transmette au HTML.

### `app.py` : recevoir, vérifier et coordonner

Les quatre routes originales restent disponibles : `/`, `/data`, `/clean`, `/dashboard`.

`request.args.get('ville', '')` lit le paramètre de l'URL. Par exemple, `/dashboard?ville=Fes` donne la chaîne `Fes`. La chaîne vide signifie « Toutes les villes ».

Le Controller obtient la liste des villes depuis les données nettoyées. Une ville inconnue affiche un message et renvoie HTTP 400, qui signifie « requête incorrecte ». Une source sans lignes affiche un message sans essayer de créer des graphiques.

Pour une sélection valide, le Controller appelle successivement le filtre, les statistiques, les interprétations et les graphiques. Il transmet les résultats à `render_template()` ; il n'effectue pas lui-même les calculs statistiques.

Les PNG sont rangés dans `plots/toutes` ou dans un dossier numéroté comme `plots/ville_0`. Le numéro vient de la position dans la liste triée des villes : aucun chemin de fichier n'est construit directement depuis le texte saisi dans l'URL.

`time_ns()` fournit un numéro ajouté aux URL des images (`?v=...`). Le navigateur demande ainsi les images à jour après chaque application du filtre, au lieu de réutiliser une ancienne copie en cache. Ce numéro n'est pas une date météo.

### Les templates HTML : afficher les résultats

`base.html` est ajouté pour partager le titre, le menu, le CSS et le pied de page. Avec `{% extends 'base.html' %}`, chaque page réutilise cette structure. Ce mécanisme de base de Jinja évite de répéter le même HTML.

Dans `dashboard.html`, le formulaire utilise `method="get"` : le navigateur place le choix dans l'URL. Le `<select name="ville">` contient les villes ; le bouton « Appliquer » recharge le dashboard. Aucun JavaScript n'est nécessaire. L'attribut `selected` conserve le choix affiché après le rechargement.

Quatre cartes présentent les statistiques. Les cinq images ont chacune une phrase d'interprétation et un texte alternatif. Le mode « Toutes les villes » précise que les pluies sont additionnées entre villes : ce total n'est pas une mesure en un seul lieu.

Dans `clean.html`, `nb` est corrigé en `nb_l`, le nom réellement envoyé par la route. Les dates sont affichées au format jour/mois/année. Les tableaux des pages de données sont placés dans une zone défilante.

`{{ tableau | safe }}` existait déjà et reste réservé au HTML produit par Pandas ; `to_html()` échappe les valeurs des cellules par défaut. Il ne faut pas utiliser `safe` pour afficher directement un texte HTML fourni par un visiteur.

### `static/css/style.css` : améliorer la présentation

Une feuille CSS commune est ajoutée : fond bleu clair, cartes blanches, touches de turquoise, navigation, espaces réguliers et chiffres lisibles. Les grilles passent à moins de colonnes sur les petits écrans. Les images suivent la largeur de leur carte. Les champs ont un label, les liens et boutons ont un indicateur de focus au clavier, et la page déclare `lang="fr"`.

### Documentation et dépendances

`requirements.txt` liste les quatre dépendances directes. Ce README remplace les explications qui décrivaient une architecture différente. `Readme.md` devient un lien vers ce document pour conserver l'ancien point d'entrée sans deux versions contradictoires.

## 5. Lire et défendre les cinq graphiques

| Graphique | Calcul | Explication simple |
|---|---|---|
| Courbe | Date et température, une ligne par ville | Montre comment la température évolue dans le temps. |
| Barres de pluie | Somme de `rain_mm` par année-mois | Compare les cumuls mensuels de la sélection. |
| Histogramme | Températures réparties en dix intervalles | Une barre haute signifie beaucoup d'observations dans cet intervalle. |
| Boxplot | Distribution des températures par année-mois | Le trait indique la médiane ; la boîte contient les 50 % centraux. Un point isolé n'est pas automatiquement une erreur. |
| Heatmap | Corrélations de Pearson entre les quatre mesures | Un coefficient proche de 1 ou -1 décrit un lien linéaire fort. Proche de 0, le lien linéaire est faible. |

Le commentaire du boxplot repère le mois avec le plus grand **écart-type**, une mesure de dispersion calculée séparément. Ce n'est pas nécessairement le mois dont la boîte est la plus haute. La corrélation peut être non calculable, notamment si une variable est constante. Une corrélation ne démontre pas une cause. Les données nettoyées contiennent des valeurs estimées et ne permettent pas à elles seules de prévoir la météo ou de conclure sur le climat à long terme.

## 6. Installation et lancement

Depuis la racine du projet :

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Sous Windows, activer plutôt l'environnement avec `venv\Scripts\activate`.

Ouvrir <http://127.0.0.1:5000/> puis le dashboard. Il faut lancer le programme depuis la racine : le nettoyage original utilise le chemin relatif `data/meteo.csv`.

Les PNG sont créés automatiquement lors de la consultation. `matplotlib.use("Agg")` permet de générer ces images sans ouvrir de fenêtre graphique.

## 7. Vérifications et limites

Les vérifications fonctionnelles couvrent les quatre pages, le CSS, toutes les villes du CSV, les cinq PNG pour chaque sélection, les statistiques de chaque sous-ensemble et le refus d'une ville inconnue. Le code de `nettoyer()` est comparé caractère par caractère avec celui présent au début de la modification. La génération ne modifie pas le DataFrame nettoyé.

Ces vérifications utilisent le client de test de Flask. Le rendu visuel et la mise en page sur téléphone restent à vérifier dans un navigateur.

Pour vérifier à la main : choisir Fes, noter le nombre de lignes et la moyenne, puis choisir Rabat. Vérifier que le choix est conservé et que les cinq graphiques se rechargent. Revenir à « Toutes les villes ». Consulter `/clean` pour voir le nombre de lignes et `/data` pour retrouver les valeurs brutes.

Le projet reste une application pédagogique locale. Les graphiques sont recalculés à chaque requête ; les images d'une même sélection sont remplacées. Les dossiers distincts séparent les villes, mais ne constituent pas une gestion des accès simultanés pour un serveur de production. `debug=True` est destiné au développement local.

## 8. Présentation orale possible

« J'ai séparé mon application en MVC. Mon Model `model.py` lit et nettoie les données, applique le filtre, calcule les statistiques et génère les graphiques. Mon Controller `app.py` reçoit la requête et appelle les fonctions du Model. Mes vues HTML affichent les résultats. J'ai conservé ma méthode de nettoyage originale. »

« Quand je choisis une ville, mon formulaire envoie une requête GET avec son nom dans l'URL. Le Controller vérifie la ville puis demande au Model de sélectionner ses lignes. Les statistiques, les cinq graphiques et leurs explications utilisent ce même tableau filtré. »

« Mon application décrit les observations du CSV. Elle ne prédit pas la météo. Le cumul de pluie de toutes les villes additionne plusieurs lieux, et une corrélation ne prouve pas une causalité. »
# Dashboard météo — MVC simple avec Flask

Ce projet lit `data/meteo.csv`, conserve la méthode de nettoyage originale, puis affiche cinq graphiques, des statistiques et des interprétations. Le code reste organisé en trois parties : **Model = `model.py`**, **Controller = `app.py`**, **View = templates HTML**. Il n'utilise ni lambda, ni Blueprint, ni base de données, ni JavaScript.

## 1. Analyse du projet de départ

La version initiale enregistrée dans Git regroupait dans `app.py` les routes Flask, le nettoyage Pandas et les graphiques. Les vues HTML étaient déjà séparées.

Au début de cette modification, l'extraction vers `model.py` était commencée, mais pas terminée :

- `lire_donnees()` et `generer_graphiques()` étaient mal indentées : le module ne pouvait pas être importé.
- `/dashboard` affichait toujours les mêmes cinq images, sans filtre.
- `/clean` envoyait `nb_l`, mais le HTML affichait `nb` : le nombre de lignes était invisible.
- Les pages étaient très simples, sans statistiques ni interprétations.
- L'ancien `Readme.md` décrivait plusieurs modules et un Blueprint qui ne correspondaient pas au code présent.

## 2. Architecture avant

```text
DASHBOARD_METEO/
├── app.py                 Routes + nettoyage + génération des graphiques
├── data/meteo.csv
├── static/plots/           Cinq images PNG
└── templates/             Pages HTML
```

```mermaid
flowchart TD
    N[Navigateur] -->|Requête HTTP| A[app.py : routes, nettoyage et graphiques]
    A -->|Lecture| D[(data/meteo.csv)]
    A -->|Sauvegarde| P[static/plots : images PNG]
    A -->|render_template| V[templates HTML]
    V -->|HTML rendu par Flask| N
    N -->|Demande les images à Flask| P
```

### Diagramme de séquence avant

```mermaid
sequenceDiagram
    actor U as Utilisateur
    participant N as Navigateur
    participant A as app.py / Flask
    participant D as meteo.csv
    participant P as static/plots
    participant V as dashboard.html
    U->>N: Ouvrir le dashboard
    N->>A: GET /dashboard
    A->>D: Lire le CSV
    D-->>A: Données brutes
    A->>A: Nettoyer les données
    A->>A: Construire les cinq graphiques
    A->>P: Enregistrer les cinq PNG
    A->>V: render_template sans sélection
    V-->>A: HTML rendu
    A-->>N: Réponse HTML
    loop Pour chaque graphique
        N->>A: GET /static/plots/...png
        A->>P: Lire le PNG
        P-->>A: Image
        A-->>N: Réponse PNG
    end
    N-->>U: Afficher les cinq graphiques
```

## 3. Architecture après

```text
DASHBOARD_METEO/
├── app.py                 Controller : routes et coordination
├── model.py               Model : lecture, nettoyage, filtre, calculs et graphiques
├── data/meteo.csv          Source originale
├── templates/             View
│   ├── base.html           Structure commune et navigation
│   ├── index.html          Accueil
│   ├── data.html           Données brutes
│   ├── clean.html          Données nettoyées
│   └── dashboard.html      Filtre, statistiques et cinq graphiques
├── static/
│   ├── css/style.css       Présentation des pages
│   └── plots/
│       ├── toutes/         Cinq graphiques de toutes les villes
│       └── ville_0/ ...    Cinq graphiques par ville, générés à la demande
├── requirements.txt
└── README.md
```

```mermaid
flowchart TD
    N[Navigateur] -->|GET /dashboard?ville=Fes| C[Controller : app.py]
    C -->|Appels de fonctions| M[Model : model.py]
    M -->|Lecture| D[(data/meteo.csv)]
    M -->|Génération| P[static/plots : PNG par sélection]
    M -->|Données, statistiques, textes et chemins PNG| C
    C -->|render_template| V[View : templates HTML]
    V -->|HTML rendu par Flask| N
    N -->|Requêtes des PNG et CSS| F[Flask : fichiers statiques]
    P --> F
    S[static/css/style.css] --> F
    F -->|Images et CSS| N
```

Dans ce MVC pédagogique, les calculs et la production des graphiques sont dans le Model. Les templates affichent les images et les résultats. Le Controller reçoit les choix de l'utilisateur et appelle les bonnes fonctions. Les fonctions Python communiquent directement : ce ne sont pas des appels réseau.

### Diagramme de séquence après : filtrer par ville

```mermaid
sequenceDiagram
    actor U as Utilisateur
    participant N as Navigateur
    participant C as app.py / Flask
    participant M as model.py
    participant D as meteo.csv
    participant P as static/plots
    participant V as dashboard.html + base.html
    U->>N: Choisir Fes, puis Appliquer
    N->>C: GET /dashboard?ville=Fes
    C->>M: nettoyer()
    M->>D: pd.read_csv()
    D-->>M: Toutes les données brutes
    M->>M: Appliquer le nettoyage original
    M-->>C: DataFrame nettoyé
    C->>C: Lister les villes et vérifier le choix
    alt Ville inconnue
        C->>V: Préparer le message d'erreur
        V-->>C: HTML
        C-->>N: Réponse HTTP 400
    else Ville valide ou toutes les villes
        C->>M: filtrer_par_ville(df, ville)
        M-->>C: Copie du DataFrame sélectionné
        C->>M: calculer_statistiques(donnees)
        M-->>C: Dictionnaire de statistiques
        C->>M: interpreter_donnees(donnees)
        M-->>C: Dictionnaire de cinq explications
        C->>M: generer_graphiques(donnees, dossier)
        M->>P: Enregistrer cinq PNG
        M-->>C: Dictionnaire des chemins des images
        C->>V: render_template avec les résultats
        V-->>C: HTML rendu
        C-->>N: Réponse HTTP 200
        loop Pour chacun des cinq PNG
            N->>C: GET /static/plots/...png?v=...
            C->>P: Lire l'image
            P-->>C: PNG
            C-->>N: Réponse PNG
        end
        N-->>U: Afficher la sélection et ses résultats
    end
```

## 4. Chaque modification, en français simple

### `model.py` : le travail sur les données

**`nettoyer()` est conservée à l'identique.** Elle lit toujours directement le CSV. Les conversions, l'ordre des opérations, la suppression des doublons, l'interpolation et les médianes n'ont pas été changés.

La fonction convertit les colonnes, supprime les dates manquantes et les doublons, interpole les températures manquantes, puis complète l'humidité, le vent et la pluie avec leur médiane respective. La médiane est la valeur du milieu d'une série triée.

Attention à ce que fait réellement ce code : le nettoyage s'applique au fichier entier, **avant le filtre**. L'interpolation suit l'ordre des lignes, même si deux lignes voisines concernent des villes différentes. Les médianes sont globales. Cette méthode est conservée à ta demande. `pd.to_datetime()` et certaines conversions numériques gardent leur comportement original : des textes invalides peuvent provoquer une erreur. Le projet suppose le même format CSV que celui fourni.

**`lire_donnees()`** est remise au bon niveau d'indentation. Elle lit le CSV sans nettoyage pour la page `/data`.

**`filtrer_par_ville(df, ville)`** est ajoutée. Si une ville est choisie, `df[df['ville'] == ville]` garde ses lignes. Si le choix est vide, elle garde toutes les lignes. `.copy()` fournit une copie pour éviter de modifier le tableau reçu.

**`calculer_statistiques(df)`** est ajoutée. Elle renvoie un dictionnaire avec le nombre d'observations, la période, la température moyenne, le minimum, le maximum, la pluie totale, l'humidité moyenne et le vent moyen. `mean()` calcule une moyenne, `sum()` un total, `min()` et `max()` les extrêmes. Les valeurs affichées sont arrondies à une décimale.

**`interpreter_donnees(df)`** est ajoutée. Elle transforme quelques résultats en phrases : mois le plus chaud en moyenne, mois avec le plus de pluie, médiane des températures, mois le plus variable et corrélation température-humidité. Les conditions `if / elif / else` suffisent. Les seuils de corrélation sont des repères pédagogiques : valeur absolue inférieure à 0,3 = faible ; inférieure à 0,7 = modérée ; sinon forte. Ce ne sont pas des tests de significativité statistique.

**`generer_graphiques(df, dossier)`** conserve les cinq types de graphiques originaux : courbe, barres, histogramme, boxplot et heatmap. Les changements sont les suivants :

- Elle reçoit les données déjà filtrées : les cinq graphiques suivent donc le même choix.
- Elle travaille sur une copie pour ne pas ajouter `mois` au tableau utilisé ailleurs.
- La courbe est triée par date et dessine une ligne par ville avec une boucle `for`. Cela évite de relier entre elles les températures de villes différentes.
- Les mois portent l'année (`2025-01`, par exemple) pour ne pas mélanger janvier de plusieurs années.
- Les titres sont en français, les axes indiquent les unités et `tight_layout()` ajuste les marges.
- La heatmap garde une échelle de -1 à 1 pour faciliter les comparaisons entre villes.
- `mkdir()` crée le dossier des PNG si nécessaire ; `plt.close()` libère chaque figure.
- La fonction renvoie les chemins des cinq images pour que le Controller les transmette au HTML.

### `app.py` : recevoir, vérifier et coordonner

Les quatre routes originales restent disponibles : `/`, `/data`, `/clean`, `/dashboard`.

`request.args.get('ville', '')` lit le paramètre de l'URL. Par exemple, `/dashboard?ville=Fes` donne la chaîne `Fes`. La chaîne vide signifie « Toutes les villes ».

Le Controller obtient la liste des villes depuis les données nettoyées. Une ville inconnue affiche un message et renvoie HTTP 400, qui signifie « requête incorrecte ». Une source sans lignes affiche un message sans essayer de créer des graphiques.

Pour une sélection valide, le Controller appelle successivement le filtre, les statistiques, les interprétations et les graphiques. Il transmet les résultats à `render_template()` ; il n'effectue pas lui-même les calculs statistiques.

Les PNG sont rangés dans `plots/toutes` ou dans un dossier numéroté comme `plots/ville_0`. Le numéro vient de la position dans la liste triée des villes : aucun chemin de fichier n'est construit directement depuis le texte saisi dans l'URL.

`time_ns()` fournit un numéro ajouté aux URL des images (`?v=...`). Le navigateur demande ainsi les images à jour après chaque application du filtre, au lieu de réutiliser une ancienne copie en cache. Ce numéro n'est pas une date météo.

### Les templates HTML : afficher les résultats

`base.html` est ajouté pour partager le titre, le menu, le CSS et le pied de page. Avec `{% extends 'base.html' %}`, chaque page réutilise cette structure. Ce mécanisme de base de Jinja évite de répéter le même HTML.

Dans `dashboard.html`, le formulaire utilise `method="get"` : le navigateur place le choix dans l'URL. Le `<select name="ville">` contient les villes ; le bouton « Appliquer » recharge le dashboard. Aucun JavaScript n'est nécessaire. L'attribut `selected` conserve le choix affiché après le rechargement.

Quatre cartes présentent les statistiques. Les cinq images ont chacune une phrase d'interprétation et un texte alternatif. Le mode « Toutes les villes » précise que les pluies sont additionnées entre villes : ce total n'est pas une mesure en un seul lieu.

Dans `clean.html`, `nb` est corrigé en `nb_l`, le nom réellement envoyé par la route. Les dates sont affichées au format jour/mois/année. Les tableaux des pages de données sont placés dans une zone défilante.

`{{ tableau | safe }}` existait déjà et reste réservé au HTML produit par Pandas ; `to_html()` échappe les valeurs des cellules par défaut. Il ne faut pas utiliser `safe` pour afficher directement un texte HTML fourni par un visiteur.

### `static/css/style.css` : améliorer la présentation

Une feuille CSS commune est ajoutée : fond bleu clair, cartes blanches, touches de turquoise, navigation, espaces réguliers et chiffres lisibles. Les grilles passent à moins de colonnes sur les petits écrans. Les images suivent la largeur de leur carte. Les champs ont un label, les liens et boutons ont un indicateur de focus au clavier, et la page déclare `lang="fr"`.

### Documentation et dépendances

`requirements.txt` liste les quatre dépendances directes. Ce README remplace les explications qui décrivaient une architecture différente. `Readme.md` devient un lien vers ce document pour conserver l'ancien point d'entrée sans deux versions contradictoires.

## 5. Lire et défendre les cinq graphiques

| Graphique | Calcul | Explication simple |
|---|---|---|
| Courbe | Date et température, une ligne par ville | Montre comment la température évolue dans le temps. |
| Barres de pluie | Somme de `rain_mm` par année-mois | Compare les cumuls mensuels de la sélection. |
| Histogramme | Températures réparties en dix intervalles | Une barre haute signifie beaucoup d'observations dans cet intervalle. |
| Boxplot | Distribution des températures par année-mois | Le trait indique la médiane ; la boîte contient les 50 % centraux. Un point isolé n'est pas automatiquement une erreur. |
| Heatmap | Corrélations de Pearson entre les quatre mesures | Un coefficient proche de 1 ou -1 décrit un lien linéaire fort. Proche de 0, le lien linéaire est faible. |

Le commentaire du boxplot repère le mois avec le plus grand **écart-type**, une mesure de dispersion calculée séparément. Ce n'est pas nécessairement le mois dont la boîte est la plus haute. La corrélation peut être non calculable, notamment si une variable est constante. Une corrélation ne démontre pas une cause. Les données nettoyées contiennent des valeurs estimées et ne permettent pas à elles seules de prévoir la météo ou de conclure sur le climat à long terme.

## 6. Installation et lancement

Depuis la racine du projet :

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Sous Windows, activer plutôt l'environnement avec `venv\Scripts\activate`.

Ouvrir <http://127.0.0.1:5000/> puis le dashboard. Il faut lancer le programme depuis la racine : le nettoyage original utilise le chemin relatif `data/meteo.csv`.

Les PNG sont créés automatiquement lors de la consultation. `matplotlib.use("Agg")` permet de générer ces images sans ouvrir de fenêtre graphique.

## 7. Vérifications et limites

Les vérifications fonctionnelles couvrent les quatre pages, le CSS, toutes les villes du CSV, les cinq PNG pour chaque sélection, les statistiques de chaque sous-ensemble et le refus d'une ville inconnue. Le code de `nettoyer()` est comparé caractère par caractère avec celui présent au début de la modification. La génération ne modifie pas le DataFrame nettoyé.

Ces vérifications utilisent le client de test de Flask. Le rendu visuel et la mise en page sur téléphone restent à vérifier dans un navigateur.

Pour vérifier à la main : choisir Fes, noter le nombre de lignes et la moyenne, puis choisir Rabat. Vérifier que le choix est conservé et que les cinq graphiques se rechargent. Revenir à « Toutes les villes ». Consulter `/clean` pour voir le nombre de lignes et `/data` pour retrouver les valeurs brutes.

Le projet reste une application pédagogique locale. Les graphiques sont recalculés à chaque requête ; les images d'une même sélection sont remplacées. Les dossiers distincts séparent les villes, mais ne constituent pas une gestion des accès simultanés pour un serveur de production. `debug=True` est destiné au développement local.

# Dashboard météo — MVC simple avec Flask

Ce projet lit `data/meteo.csv`, conserve la méthode de nettoyage originale, puis affiche cinq graphiques, des statistiques et des interprétations. Le code reste organisé en trois parties : **Model = `model.py`**, **Controller = `app.py`**, **View = templates HTML**. Il n'utilise ni lambda, ni Blueprint, ni base de données, ni JavaScript.

## 1. Analyse du projet de départ

La version initiale enregistrée dans Git regroupait dans `app.py` les routes Flask, le nettoyage Pandas et les graphiques. Les vues HTML étaient déjà séparées.

Au début de cette modification, l'extraction vers `model.py` était commencée, mais pas terminée :

- `lire_donnees()` et `generer_graphiques()` étaient mal indentées : le module ne pouvait pas être importé.
- `/dashboard` affichait toujours les mêmes cinq images, sans filtre.
- `/clean` envoyait `nb_l`, mais le HTML affichait `nb` : le nombre de lignes était invisible.
- Les pages étaient très simples, sans statistiques ni interprétations.
- L'ancien `Readme.md` décrivait plusieurs modules et un Blueprint qui ne correspondaient pas au code présent.

## 2. Architecture avant

```text
DASHBOARD_METEO/
├── app.py                 Routes + nettoyage + génération des graphiques
├── data/meteo.csv
├── static/plots/           Cinq images PNG
└── templates/             Pages HTML
```

```mermaid
flowchart TD
    N[Navigateur] -->|Requête HTTP| A[app.py : routes, nettoyage et graphiques]
    A -->|Lecture| D[(data/meteo.csv)]
    A -->|Sauvegarde| P[static/plots : images PNG]
    A -->|render_template| V[templates HTML]
    V -->|HTML rendu par Flask| N
    N -->|Demande les images à Flask| P
```

### Diagramme de séquence avant

```mermaid
sequenceDiagram
    actor U as Utilisateur
    participant N as Navigateur
    participant A as app.py / Flask
    participant D as meteo.csv
    participant P as static/plots
    participant V as dashboard.html
    U->>N: Ouvrir le dashboard
    N->>A: GET /dashboard
    A->>D: Lire le CSV
    D-->>A: Données brutes
    A->>A: Nettoyer les données
    A->>A: Construire les cinq graphiques
    A->>P: Enregistrer les cinq PNG
    A->>V: render_template sans sélection
    V-->>A: HTML rendu
    A-->>N: Réponse HTML
    loop Pour chaque graphique
        N->>A: GET /static/plots/...png
        A->>P: Lire le PNG
        P-->>A: Image
        A-->>N: Réponse PNG
    end
    N-->>U: Afficher les cinq graphiques
```

## 3. Architecture après

```text
DASHBOARD_METEO/
├── app.py                 Controller : routes et coordination
├── model.py               Model : lecture, nettoyage, filtre, calculs et graphiques
├── data/meteo.csv          Source originale
├── templates/             View
│   ├── base.html           Structure commune et navigation
│   ├── index.html          Accueil
│   ├── data.html           Données brutes
│   ├── clean.html          Données nettoyées
│   └── dashboard.html      Filtre, statistiques et cinq graphiques
├── static/
│   ├── css/style.css       Présentation des pages
│   └── plots/
│       ├── toutes/         Cinq graphiques de toutes les villes
│       └── ville_0/ ...    Cinq graphiques par ville, générés à la demande
├── requirements.txt
└── README.md
```

```mermaid
flowchart TD
    N[Navigateur] -->|GET /dashboard?ville=Fes| C[Controller : app.py]
    C -->|Appels de fonctions| M[Model : model.py]
    M -->|Lecture| D[(data/meteo.csv)]
    M -->|Génération| P[static/plots : PNG par sélection]
    M -->|Données, statistiques, textes et chemins PNG| C
    C -->|render_template| V[View : templates HTML]
    V -->|HTML rendu par Flask| N
    N -->|Requêtes des PNG et CSS| F[Flask : fichiers statiques]
    P --> F
    S[static/css/style.css] --> F
    F -->|Images et CSS| N
```

Dans ce MVC pédagogique, les calculs et la production des graphiques sont dans le Model. Les templates affichent les images et les résultats. Le Controller reçoit les choix de l'utilisateur et appelle les bonnes fonctions. Les fonctions Python communiquent directement : ce ne sont pas des appels réseau.

### Diagramme de séquence après : filtrer par ville

```mermaid
sequenceDiagram
    actor U as Utilisateur
    participant N as Navigateur
    participant C as app.py / Flask
    participant M as model.py
    participant D as meteo.csv
    participant P as static/plots
    participant V as dashboard.html + base.html
    U->>N: Choisir Fes, puis Appliquer
    N->>C: GET /dashboard?ville=Fes
    C->>M: nettoyer()
    M->>D: pd.read_csv()
    D-->>M: Toutes les données brutes
    M->>M: Appliquer le nettoyage original
    M-->>C: DataFrame nettoyé
    C->>C: Lister les villes et vérifier le choix
    alt Ville inconnue
        C->>V: Préparer le message d'erreur
        V-->>C: HTML
        C-->>N: Réponse HTTP 400
    else Ville valide ou toutes les villes
        C->>M: filtrer_par_ville(df, ville)
        M-->>C: Copie du DataFrame sélectionné
        C->>M: calculer_statistiques(donnees)
        M-->>C: Dictionnaire de statistiques
        C->>M: interpreter_donnees(donnees)
        M-->>C: Dictionnaire de cinq explications
        C->>M: generer_graphiques(donnees, dossier)
        M->>P: Enregistrer cinq PNG
        M-->>C: Dictionnaire des chemins des images
        C->>V: render_template avec les résultats
        V-->>C: HTML rendu
        C-->>N: Réponse HTTP 200
        loop Pour chacun des cinq PNG
            N->>C: GET /static/plots/...png?v=...
            C->>P: Lire l'image
            P-->>C: PNG
            C-->>N: Réponse PNG
        end
        N-->>U: Afficher la sélection et ses résultats
    end
```

## 4. Chaque modification, en français simple

### `model.py` : le travail sur les données

**`nettoyer()` est conservée à l'identique.** Elle lit toujours directement le CSV. Les conversions, l'ordre des opérations, la suppression des doublons, l'interpolation et les médianes n'ont pas été changés.

La fonction convertit les colonnes, supprime les dates manquantes et les doublons, interpole les températures manquantes, puis complète l'humidité, le vent et la pluie avec leur médiane respective. La médiane est la valeur du milieu d'une série triée.

Attention à ce que fait réellement ce code : le nettoyage s'applique au fichier entier, **avant le filtre**. L'interpolation suit l'ordre des lignes, même si deux lignes voisines concernent des villes différentes. Les médianes sont globales. Cette méthode est conservée à ta demande. `pd.to_datetime()` et certaines conversions numériques gardent leur comportement original : des textes invalides peuvent provoquer une erreur. Le projet suppose le même format CSV que celui fourni.

**`lire_donnees()`** est remise au bon niveau d'indentation. Elle lit le CSV sans nettoyage pour la page `/data`.

**`filtrer_par_ville(df, ville)`** est ajoutée. Si une ville est choisie, `df[df['ville'] == ville]` garde ses lignes. Si le choix est vide, elle garde toutes les lignes. `.copy()` fournit une copie pour éviter de modifier le tableau reçu.

**`calculer_statistiques(df)`** est ajoutée. Elle renvoie un dictionnaire avec le nombre d'observations, la période, la température moyenne, le minimum, le maximum, la pluie totale, l'humidité moyenne et le vent moyen. `mean()` calcule une moyenne, `sum()` un total, `min()` et `max()` les extrêmes. Les valeurs affichées sont arrondies à une décimale.

**`interpreter_donnees(df)`** est ajoutée. Elle transforme quelques résultats en phrases : mois le plus chaud en moyenne, mois avec le plus de pluie, médiane des températures, mois le plus variable et corrélation température-humidité. Les conditions `if / elif / else` suffisent. Les seuils de corrélation sont des repères pédagogiques : valeur absolue inférieure à 0,3 = faible ; inférieure à 0,7 = modérée ; sinon forte. Ce ne sont pas des tests de significativité statistique.

**`generer_graphiques(df, dossier)`** conserve les cinq types de graphiques originaux : courbe, barres, histogramme, boxplot et heatmap. Les changements sont les suivants :

- Elle reçoit les données déjà filtrées : les cinq graphiques suivent donc le même choix.
- Elle travaille sur une copie pour ne pas ajouter `mois` au tableau utilisé ailleurs.
- La courbe est triée par date et dessine une ligne par ville avec une boucle `for`. Cela évite de relier entre elles les températures de villes différentes.
- Les mois portent l'année (`2025-01`, par exemple) pour ne pas mélanger janvier de plusieurs années.
- Les titres sont en français, les axes indiquent les unités et `tight_layout()` ajuste les marges.
- La heatmap garde une échelle de -1 à 1 pour faciliter les comparaisons entre villes.
- `mkdir()` crée le dossier des PNG si nécessaire ; `plt.close()` libère chaque figure.
- La fonction renvoie les chemins des cinq images pour que le Controller les transmette au HTML.

### `app.py` : recevoir, vérifier et coordonner

Les quatre routes originales restent disponibles : `/`, `/data`, `/clean`, `/dashboard`.

`request.args.get('ville', '')` lit le paramètre de l'URL. Par exemple, `/dashboard?ville=Fes` donne la chaîne `Fes`. La chaîne vide signifie « Toutes les villes ».

Le Controller obtient la liste des villes depuis les données nettoyées. Une ville inconnue affiche un message et renvoie HTTP 400, qui signifie « requête incorrecte ». Une source sans lignes affiche un message sans essayer de créer des graphiques.

Pour une sélection valide, le Controller appelle successivement le filtre, les statistiques, les interprétations et les graphiques. Il transmet les résultats à `render_template()` ; il n'effectue pas lui-même les calculs statistiques.

Les PNG sont rangés dans `plots/toutes` ou dans un dossier numéroté comme `plots/ville_0`. Le numéro vient de la position dans la liste triée des villes : aucun chemin de fichier n'est construit directement depuis le texte saisi dans l'URL.

`time_ns()` fournit un numéro ajouté aux URL des images (`?v=...`). Le navigateur demande ainsi les images à jour après chaque application du filtre, au lieu de réutiliser une ancienne copie en cache. Ce numéro n'est pas une date météo.

### Les templates HTML : afficher les résultats

`base.html` est ajouté pour partager le titre, le menu, le CSS et le pied de page. Avec `{% extends 'base.html' %}`, chaque page réutilise cette structure. Ce mécanisme de base de Jinja évite de répéter le même HTML.

Dans `dashboard.html`, le formulaire utilise `method="get"` : le navigateur place le choix dans l'URL. Le `<select name="ville">` contient les villes ; le bouton « Appliquer » recharge le dashboard. Aucun JavaScript n'est nécessaire. L'attribut `selected` conserve le choix affiché après le rechargement.

Quatre cartes présentent les statistiques. Les cinq images ont chacune une phrase d'interprétation et un texte alternatif. Le mode « Toutes les villes » précise que les pluies sont additionnées entre villes : ce total n'est pas une mesure en un seul lieu.

Dans `clean.html`, `nb` est corrigé en `nb_l`, le nom réellement envoyé par la route. Les dates sont affichées au format jour/mois/année. Les tableaux des pages de données sont placés dans une zone défilante.

`{{ tableau | safe }}` existait déjà et reste réservé au HTML produit par Pandas ; `to_html()` échappe les valeurs des cellules par défaut. Il ne faut pas utiliser `safe` pour afficher directement un texte HTML fourni par un visiteur.

### `static/css/style.css` : améliorer la présentation

Une feuille CSS commune est ajoutée : fond bleu clair, cartes blanches, touches de turquoise, navigation, espaces réguliers et chiffres lisibles. Les grilles passent à moins de colonnes sur les petits écrans. Les images suivent la largeur de leur carte. Les champs ont un label, les liens et boutons ont un indicateur de focus au clavier, et la page déclare `lang="fr"`.

### Documentation et dépendances

`requirements.txt` liste les quatre dépendances directes. Ce README remplace les explications qui décrivaient une architecture différente. `Readme.md` devient un lien vers ce document pour conserver l'ancien point d'entrée sans deux versions contradictoires.

## 5. Lire et défendre les cinq graphiques

| Graphique | Calcul | Explication simple |
|---|---|---|
| Courbe | Date et température, une ligne par ville | Montre comment la température évolue dans le temps. |
| Barres de pluie | Somme de `rain_mm` par année-mois | Compare les cumuls mensuels de la sélection. |
| Histogramme | Températures réparties en dix intervalles | Une barre haute signifie beaucoup d'observations dans cet intervalle. |
| Boxplot | Distribution des températures par année-mois | Le trait indique la médiane ; la boîte contient les 50 % centraux. Un point isolé n'est pas automatiquement une erreur. |
| Heatmap | Corrélations de Pearson entre les quatre mesures | Un coefficient proche de 1 ou -1 décrit un lien linéaire fort. Proche de 0, le lien linéaire est faible. |

Le commentaire du boxplot repère le mois avec le plus grand **écart-type**, une mesure de dispersion calculée séparément. Ce n'est pas nécessairement le mois dont la boîte est la plus haute. La corrélation peut être non calculable, notamment si une variable est constante. Une corrélation ne démontre pas une cause. Les données nettoyées contiennent des valeurs estimées et ne permettent pas à elles seules de prévoir la météo ou de conclure sur le climat à long terme.

## 6. Installation et lancement

Depuis la racine du projet :

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Sous Windows, activer plutôt l'environnement avec `venv\Scripts\activate`.

Ouvrir <http://127.0.0.1:5000/> puis le dashboard. Il faut lancer le programme depuis la racine : le nettoyage original utilise le chemin relatif `data/meteo.csv`.

Les PNG sont créés automatiquement lors de la consultation. `matplotlib.use("Agg")` permet de générer ces images sans ouvrir de fenêtre graphique.

## 7. Vérifications et limites

Les vérifications fonctionnelles couvrent les quatre pages, le CSS, toutes les villes du CSV, les cinq PNG pour chaque sélection, les statistiques de chaque sous-ensemble et le refus d'une ville inconnue. Le code de `nettoyer()` est comparé caractère par caractère avec celui présent au début de la modification. La génération ne modifie pas le DataFrame nettoyé.

Ces vérifications utilisent le client de test de Flask. Le rendu visuel et la mise en page sur téléphone restent à vérifier dans un navigateur.

Pour vérifier à la main : choisir Fes, noter le nombre de lignes et la moyenne, puis choisir Rabat. Vérifier que le choix est conservé et que les cinq graphiques se rechargent. Revenir à « Toutes les villes ». Consulter `/clean` pour voir le nombre de lignes et `/data` pour retrouver les valeurs brutes.

Le projet reste une application pédagogique locale. Les graphiques sont recalculés à chaque requête ; les images d'une même sélection sont remplacées. Les dossiers distincts séparent les villes, mais ne constituent pas une gestion des accès simultanés pour un serveur de production. `debug=True` est destiné au développement local.

## 8. Présentation orale possible

« J'ai séparé mon application en MVC. Mon Model `model.py` lit et nettoie les données, applique le filtre, calcule les statistiques et génère les graphiques. Mon Controller `app.py` reçoit la requête et appelle les fonctions du Model. Mes vues HTML affichent les résultats. J'ai conservé ma méthode de nettoyage originale. »

« Quand je choisis une ville, mon formulaire envoie une requête GET avec son nom dans l'URL. Le Controller vérifie la ville puis demande au Model de sélectionner ses lignes. Les statistiques, les cinq graphiques et leurs explications utilisent ce même tableau filtré. »

« Mon application décrit les observations du CSV. Elle ne prédit pas la météo. Le cumul de pluie de toutes les villes additionne plusieurs lieux, et une corrélation ne prouve pas une causalité. »
