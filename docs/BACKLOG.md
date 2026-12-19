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
| à créer | Simplifier les couches données et analytics | Dan (@rayzzen07) | Coéquipier 2 | Branche prête, PR à ouvrir |
| à créer | Dashboard Dash | Coéquipier 2 | Dan (@rayzzen07) | À faire |
| à créer | CI GitHub Actions | Coéquipier 3 | Dan (@rayzzen07) | À faire |
| à créer | README final et version `v1.0.0` | Coéquipier 3 | Coéquipier 2 | À faire |

À deux, le coéquipier 2 développe aussi la CI, et Dan développe le README, relu par le coéquipier 2.

Le cahier des charges, la structure, les données et l'analytics (PR #1 à #4) ont été intégrés
avant la mise en place de cette règle, sans Issue ni review. La première tâche
permet de faire relire le code des données et de l'analytics.

## Détail des tâches

### Simplifier les couches données et analytics

**Objectif :** rendre le code lisible et explicable par toute l'équipe, sans changer les résultats.

- [ ] une formule par fonction dans `src/analytics/performance.py`
- [ ] `load_prices()` renvoie `(prix, source)`
- [ ] performances identiques à celles obtenues avant la simplification

**Fichiers :** `src/data/`, `src/analytics/`, `scripts/`, `tests/`. **Dépendances :** aucune.
**Résultat vérifiable :** `pytest -q` passe.

### Dashboard Dash

**Objectif :** comparer visuellement MSFT et GOOGL au S&P 500.

- [ ] graphique des trois courbes en base 100
- [ ] indicateurs de performance par instrument et pour l'indice
- [ ] au moins un contrôle interactif (période ou métrique)
- [ ] période, fréquence, unités et source des données affichées
- [ ] message clair si les données sont absentes ou incomplètes

**Fichiers :** `src/app/`. **Dépendances :** la simplification doit être mergée.
**Résultat vérifiable :** `python -m src.app.dashboard` ouvre la page sur http://127.0.0.1:8050.

### CI GitHub Actions

**Objectif :** vérifier automatiquement chaque Pull Request.

- [ ] job qualité : `ruff check .` et `ruff format --check .`
- [ ] job tests : `pytest -q`, sans appel à Yahoo Finance
- [ ] Python 3.12 sous Linux, aucun secret

**Fichiers :** `.github/workflows/`. **Dépendances :** aucune.
**Résultat vérifiable :** les deux jobs sont verts sur une Pull Request.

### README final et version v1.0.0

**Objectif :** permettre à quelqu'un d'extérieur de lancer le projet depuis un clone propre.

- [ ] installation, lancement et tests (terminal Linux)
- [ ] source des données et limites connues
- [ ] lien vers `docs/PROJECT_SCOPE.md`
- [ ] tag `v1.0.0` après le dernier merge

**Fichiers :** `README.md`. **Dépendances :** dashboard et CI mergés.
**Résultat vérifiable :** un membre suit le README dans un dossier vide et l'application se lance.
