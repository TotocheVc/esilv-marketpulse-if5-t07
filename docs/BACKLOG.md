# Backlog et collaboration

## Règle de l'équipe

1. **Issue** : on décrit la tâche, on choisit un développeur et un reviewer différents.
2. **Branche** : le développeur part de `main` à jour (`Prenom-Nom/description`).
3. **Pull Request** : elle contient `Closes #N`, où N est le numéro de l'Issue.
4. **Review** : le reviewer lance le code, commente, puis approuve ou demande un changement.
5. **Merge** : seulement après l'approbation et avec des tests qui passent.

## Tâches

Une fois l'Issue créée, remplacer « à créer » par son numéro et compléter les comptes GitHub.

| Issue | Tâche | Développeur | Reviewer | Statut |
|---|---|---|---|---|
| à créer | Rédiger le cahier des charges initial | Dan (@rayzzen07) | Coéquipier 3 (relecture après merge, à faire) | Fait, PR #1 |
| à créer | Initialiser la structure du dépôt | Dan (@rayzzen07) | Coéquipier 4 (relecture après merge, à faire) | Fait, PR #2 |
| à créer | Couche données : acquisition Yahoo et normalisation | Dan (@rayzzen07) | Coéquipier 2 (relecture après merge, à faire) | Fait, PR #3 |
| à créer | Analytics : comparer deux instruments au S&P 500 | Dan (@rayzzen07) | Coéquipier 3 (relecture après merge, à faire) | Fait, PR #4 |
| à créer | Simplifier les couches données et analytics | Dan (@rayzzen07) | Coéquipier 2 | Branche prête, PR à ouvrir |
| à créer | Compléter l'équipe et faire valider le cahier des charges | Dan (@rayzzen07) | Coéquipier 3 | À faire |
| à créer | Dashboard : graphique des trois courbes | Coéquipier 2 | Dan (@rayzzen07) | À faire |
| à créer | Dashboard : indicateurs de performance | Coéquipier 2 | Coéquipier 4 | À faire |
| à créer | Dashboard : choix de la période et de la métrique | Coéquipier 3 | Coéquipier 2 | À faire |
| à créer | Dashboard : source des données et messages d'erreur | Coéquipier 3 | Coéquipier 4 | À faire |
| à créer | CI : contrôle qualité et tests à chaque PR | Coéquipier 4 | Dan (@rayzzen07) | À faire |
| à créer | Tests du dashboard | Coéquipier 4 | Coéquipier 3 | À faire |
| à créer | README : installation, lancement et limites | Coéquipier 4 | Coéquipier 2 | À faire |
| à créer | Vérification sur clone propre et version v1.0.0 | Dan (@rayzzen07) | Coéquipier 4 | À faire |

L'équipe compte quatre membres : chacun développe au moins deux tâches et en relit au moins deux.
Si une tâche doit changer de responsable, on le note dans l'Issue et dans ce tableau.

Les quatre premières tâches (PR #1 à #4) ont été intégrées avant la mise en place de cette
règle, sans Issue ni review. Leurs Issues sont créées après coup pour garder une trace complète,
et une relecture par un autre membre reste à faire.

## Détail des tâches

### Rédiger le cahier des charges initial

Issue créée après coup pour documenter un travail déjà intégré par la PR #1.

**Objectif :** définir la question financière, les instruments et le périmètre avant de coder.

- [x] indice `^GSPC`, instruments `MSFT` et `GOOGL` justifiés
- [x] période, fréquence, champ de prix et gestion des dates manquantes
- [x] KPI, maquette du dashboard, risques et exclusions

**Fichiers :** `docs/PROJECT_SCOPE.md`.
**Réalisée dans :** #1, mergée le 07/12/2026 sans review.

### Initialiser la structure du dépôt

Issue créée après coup pour documenter un travail déjà intégré par la PR #2.

**Objectif :** partir d'une architecture simple et connue de toute l'équipe.

- [x] dossiers `src/data`, `src/analytics`, `src/app`, `tests`, `scripts` et `.github/workflows`
- [x] `.gitignore` et `requirements.txt`

**Fichiers :** racine du dépôt, `src/`, `tests/`, `scripts/`.
**Réalisée dans :** #2, mergée le 07/12/2026 sans review.

### Couche données : acquisition Yahoo et normalisation

Issue créée après coup pour documenter un travail déjà intégré par la PR #3.

**Objectif :** obtenir les trois séries de prix dans un format commun.

- [x] téléchargement des clôtures ajustées sur un an
- [x] dates triées et sans doublon, prix invalides traités comme manquants
- [x] échantillon hors ligne distingué des données LIVE
- [x] tests sans appel à Internet

**Fichiers :** `src/data/`, `scripts/download_data.py`, `data/sample/`, `tests/test_data_loader.py`.
**Réalisée dans :** #3, mergée le 07/12/2026 sans review.

### Analytics : comparer deux instruments au S&P 500

Issue créée après coup pour documenter un travail déjà intégré par la PR #4.

**Objectif :** mesurer si MSFT et GOOGL ont fait mieux que l'indice.

- [x] trois séries alignées sur les mêmes dates
- [x] base 100 qui démarre à 100 et rendements cohérents
- [x] écart de performance de chaque instrument avec l'indice
- [x] dates manquantes gérées et tests déterministes

**Fichiers :** `src/analytics/performance.py`, `tests/test_analytics.py`.
**Réalisée dans :** #4, mergée le 07/12/2026 sans review.

### Simplifier les couches données et analytics

**Objectif :** rendre le code lisible et explicable par toute l'équipe, sans changer les résultats.

- [ ] une formule par fonction dans `src/analytics/performance.py`
- [ ] `load_prices()` renvoie `(prix, source)`
- [ ] performances identiques à celles obtenues avant la simplification

**Fichiers :** `src/data/`, `src/analytics/`, `scripts/`, `tests/`. **Dépendances :** aucune.
**Résultat vérifiable :** `pytest -q` passe.

### Compléter l'équipe et faire valider le cahier des charges

**Objectif :** identifier les rôles et obtenir l'accord de l'intervenant sur l'indice et les deux instruments.

- [ ] noms, comptes GitHub et rôles de tous les membres
- [ ] choix `^GSPC`, `MSFT` et `GOOGL` validés par l'intervenant, avec la date
- [ ] lien vers le backlog

**Fichiers :** `docs/PROJECT_SCOPE.md`, `docs/BACKLOG.md`. **Dépendances :** aucune.
**Résultat vérifiable :** le statut du cahier des charges passe de « Brouillon » à « Validé ».

### Dashboard : graphique des trois courbes

**Objectif :** comparer visuellement MSFT et GOOGL au S&P 500.

- [ ] l'application Dash se lance en local
- [ ] trois courbes en base 100 sur les dates communes
- [ ] titre, légende, période, fréquence et unités affichés

**Fichiers :** `src/app/`. **Dépendances :** simplification mergée.
**Résultat vérifiable :** `python -m src.app.dashboard` ouvre la page sur http://127.0.0.1:8050.

### Dashboard : indicateurs de performance

**Objectif :** lire la performance de chaque série sans interpréter le graphique.

- [ ] performance cumulée de MSFT, GOOGL et de l'indice
- [ ] écart de chaque instrument avec l'indice, en points de %
- [ ] valeurs issues de `summary_table`, sans recalcul dans le dashboard

**Fichiers :** `src/app/`. **Dépendances :** graphique des trois courbes.
**Résultat vérifiable :** les valeurs affichées sont celles de `summary_table`.

### Dashboard : choix de la période et de la métrique

**Objectif :** explorer les résultats sur une période plus courte ou avec une autre mesure.

- [ ] choix de la période : 1, 3, 6 mois ou 1 an
- [ ] choix entre base 100 et écart avec l'indice
- [ ] la base 100 repart de 100 au début de la période choisie
- [ ] les indicateurs suivent la période choisie

**Fichiers :** `src/app/`. **Dépendances :** graphique et indicateurs.
**Résultat vérifiable :** changer la période met à jour le graphique et les indicateurs.

### Dashboard : source des données et messages d'erreur

**Objectif :** ne jamais afficher un graphique faux ni confondre l'échantillon avec des données LIVE.

- [ ] source affichée : LIVE ou ÉCHANTILLON
- [ ] nombre de prix manquants par série affiché
- [ ] message clair si les données sont absentes ou insuffisantes

**Fichiers :** `src/app/`. **Dépendances :** graphique des trois courbes.
**Résultat vérifiable :** sans fichier de données, la page affiche un message et ne plante pas.

### CI : contrôle qualité et tests à chaque PR

**Objectif :** vérifier automatiquement chaque Pull Request.

- [ ] job qualité : `ruff check .` et `ruff format --check .`
- [ ] job tests : `pytest -q`, sans appel à Yahoo Finance
- [ ] Python 3.12 sous Linux, aucun secret

**Fichiers :** `.github/workflows/`. **Dépendances :** aucune.
**Résultat vérifiable :** les deux jobs sont verts sur une Pull Request.

### Tests du dashboard

**Objectif :** détecter une régression de l'affichage avant le merge.

- [ ] le graphique contient trois courbes
- [ ] un changement de période modifie les données affichées
- [ ] le cas des données absentes est testé
- [ ] aucun appel à Internet

**Fichiers :** `tests/`. **Dépendances :** choix de la période et messages d'erreur.
**Résultat vérifiable :** `pytest -q` passe, en local et dans la CI.

### README : installation, lancement et limites

**Objectif :** permettre à quelqu'un d'extérieur de lancer le projet.

- [ ] installation, lancement et tests dans un terminal Linux
- [ ] source des données et limites connues
- [ ] lien vers `docs/PROJECT_SCOPE.md`

**Fichiers :** `README.md`. **Dépendances :** dashboard et CI mergés.
**Résultat vérifiable :** un lecteur lance l'application en suivant seulement le README.

### Vérification sur clone propre et version v1.0.0

**Objectif :** livrer une version identifiable et reproductible.

- [ ] clone, installation, tests et lancement réussis dans un dossier vide sous Linux
- [ ] problèmes trouvés corrigés ou notés dans les limites
- [ ] tag annoté `v1.0.0` sur `main`

**Fichiers :** `README.md` si une correction est nécessaire. **Dépendances :** toutes les autres tâches.
**Résultat vérifiable :** le tag `v1.0.0` est visible sur GitHub.
