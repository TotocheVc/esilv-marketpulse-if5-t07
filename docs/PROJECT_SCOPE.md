# MarketPulse — Cahier des charges initial (PROJECT_SCOPE)

| Champ | Valeur |
|---|---|
| Groupe / équipe | IF5 — T07 |
| Dépôt | https://github.com/TotocheVc/esilv-marketpulse-if5-t07 |
| Version du document | 0.1 — 07/12/2026 |
| Statut | **Brouillon — à valider par l'intervenant** |

## 1. Équipe et rôles

| Membre | Compte GitHub | Développe | Relit |
|---|---|---|---|
| Dan Cohen-Scali | @rayzzen07 | Cahier des charges, structure, données, analytics, version finale | Graphique du dashboard, CI |
| _Coéquipier 2, à compléter_ | _@..._ | Dashboard : graphique et indicateurs | Données, simplification, période et métrique, README |
| _Coéquipier 3, à compléter_ | _@..._ | Dashboard : période, métrique, source et messages d'erreur | Cahier des charges, analytics, tests du dashboard |
| _Coéquipier 4, à compléter_ | _@..._ | CI, tests du dashboard, README | Structure, indicateurs, messages d'erreur, version finale |

Référent : _à compléter_. Le détail des tâches est dans [BACKLOG.md](BACKLOG.md).

Le référent coordonne, mais n'est pas le développeur unique : chaque membre développe au moins une Issue et en relit au moins une autre.

## 2. Question financière et public visé

**Question :** sur les 12 derniers mois, deux grandes valeurs technologiques américaines, Microsoft et Alphabet, ont-elles fait mieux ou moins bien que le marché actions américain dans son ensemble (S&P 500), et laquelle des deux a le plus surperformé ?

**Pourquoi ce choix :** MSFT et GOOGL font partie des plus grosses capitalisations du S&P 500. Elles pèsent donc directement sur l'indice. Les comparer à l'indice permet de voir si la performance du marché est « tirée » par ces valeurs ou si elles ont décroché.

**Public visé :** un étudiant ou un investisseur particulier qui veut une vue rapide et reproductible de la performance relative, sans outil professionnel.

## 3. Univers d'instruments

| Rôle | Nom | Ticker Yahoo | Place de cotation | Devise | Lien avec l'indice |
|---|---|---|---|---|---|
| Indice de référence | S&P 500 | `^GSPC` | Indice calculé par S&P Dow Jones Indices (actions NYSE / NASDAQ) | USD (points) | — |
| Instrument A | Microsoft Corp. | `MSFT` | NASDAQ | USD | Composant du S&P 500 (secteur Information Technology) |
| Instrument B | Alphabet Inc. (classe A) | `GOOGL` | NASDAQ | USD | Composant du S&P 500 (secteur Communication Services) |

- **Source :** Yahoo Finance via la librairie Python `yfinance` (accès gratuit, sans clé API). Bloomberg n'est pas utilisé.
- **AAPL** est exclu, conformément au cadrage.
- **Disponibilité :** les trois séries sont disponibles en quotidien sur Yahoo Finance depuis bien plus d'un an.

## 4. Données : période, fréquence, champs et hypothèses

- **Période :** 1 an glissant. Valeur par défaut figée pour la reproductibilité : **du 01/12/2025 au 30/11/2026**. La période est un paramètre du script et du dashboard.
- **Fréquence :** quotidienne (jours de bourse US).
- **Champ de prix :** `Adj Close` (clôture ajustée des dividendes et des splits) pour MSFT et GOOGL. Pour `^GSPC`, la clôture ajustée est égale à la clôture : il s'agit d'un indice de prix, sans dividendes réinvestis.
  - *Limite assumée :* les actions sont comparées en rendement total (dividendes inclus) à un indice de prix. L'écart lié aux dividendes, d'environ 1 à 1,5 % par an pour le S&P 500, est documenté et non corrigé.
- **Unités :** prix en USD, indice en points. Les comparaisons se font en **base 100** (sans unité) et en **%**.
- **Jours non cotés / dates manquantes :**
  1. Les trois séries sont alignées sur l'**intersection** de leurs dates (jointure *inner*). On ne garde que les jours où les trois instruments ont un prix.
  2. Aucune valeur n'est inventée : pas d'interpolation, ni de forward-fill par défaut.
  3. Le nombre de dates supprimées par instrument est calculé et affiché dans le dashboard (contrôle qualité).
  4. Si une série est vide ou si moins de 2 dates communes subsistent, l'application affiche un message explicite au lieu d'un graphique faux.
- **Hors ligne / tests :** un jeu de données d'exemple (`data/sample/`) et des fixtures déterministes dans `tests/` permettent de lancer les tests et la CI sans connexion. Le dashboard indique clairement s'il affiche des **données LIVE (Yahoo)** ou un **ÉCHANTILLON hors ligne**.

## 5. Calculs (analytics)

Pour chaque série *i* et chaque date *t* commune :

| Indicateur | Formule | Obligatoire |
|---|---|---|
| Rendement quotidien | r(t) = P(t) / P(t-1) − 1 | Oui |
| Base 100 | B(t) = 100 × P(t) / P(t0) (vaut 100 à la première date) | Oui |
| Performance cumulée | P(T) / P(t0) − 1 | Oui |
| Écart de performance vs indice | Perf cumulée(instrument) − Perf cumulée(S&P 500), en points de % | Oui |
| Volatilité annualisée | écart-type(r) × √252 | Facultatif |
| Drawdown maximal | min(P(t) / max(P(≤t)) − 1) | Facultatif |
| Corrélation avec l'indice | corr(r_instrument, r_indice) | Facultatif |

## 6. Dashboard Dash (maquette)

```
+-------------------------------------------------------------------+
| MarketPulse — MSFT & GOOGL vs S&P 500        [Source: LIVE/ÉCHANT.]|
| Période : 01/12/2025 → 30/11/2026 | Quotidien | Base 100 / %      |
+-------------------------------------------------------------------+
| [Sélecteur période: 1M 3M 6M 1A]   [Métrique: Base 100 | Rdt cumulé]|
+-------------------------------------------------------------------+
|                                                                   |
|      Graphique : 3 courbes (MSFT, GOOGL, S&P 500)                 |
|                                                                   |
+-------------------------------------------------------------------+
| KPI MSFT        | KPI GOOGL       | KPI S&P 500                    |
| Perf : +x %     | Perf : +y %     | Perf : +z %                    |
| vs indice : ±pp | vs indice : ±pp | —                              |
| (Vol, MaxDD)    | (Vol, MaxDD)    | (Vol, MaxDD)                   |
+-------------------------------------------------------------------+
| Qualité données : n dates communes, k dates retirées / message    |
+-------------------------------------------------------------------+
```

Interactions minimum : **sélection de la période** (sous-fenêtre de l'année, la base 100 étant recalculée au début de la fenêtre) et **choix de la métrique** affichée.

## 7. Architecture

```
src/data/        acquisition Yahoo + chargement échantillon + normalisation
src/analytics/   alignement, rendements, base 100, performances, écarts
src/app/         dashboard Dash
scripts/         commandes réutilisables (téléchargement, lancement)
tests/           tests pytest avec données déterministes (hors ligne)
data/sample/     échantillon CSV hors ligne
.github/workflows/  CI : ruff + pytest
```

## 8. Backlog

Les Issues GitHub constituent le backlog : https://github.com/TotocheVc/esilv-marketpulse-if5-t07/issues
Leur contenu initial est décrit dans [`docs/BACKLOG.md`](BACKLOG.md). Chaque Issue indique l'objectif, les critères d'acceptation, le développeur, le reviewer et le résultat vérifiable.

## 9. Lancement et tests (cible)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/download_data.py      # données LIVE Yahoo (optionnel)
python -m src.app.dashboard          # dashboard sur http://127.0.0.1:8050
pytest -q
ruff check . && ruff format --check .
```

## 10. Risques, dépendances et exclusions

| Risque / dépendance | Mitigation |
|---|---|
| Yahoo Finance indisponible ou API `yfinance` modifiée | Repli automatique sur l'échantillon hors ligne, avec un message dans le dashboard |
| Dates non alignées entre indice et actions | Jointure sur les dates communes et compteur de dates retirées |
| Données incomplètes ou vides | Validation à l'entrée et message d'erreur explicite |
| Écart rendement total / indice de prix | Limite documentée (section 4) |

**Exclusions explicites :** pas de déploiement en ligne, pas de Docker, pas de base de données, pas de Bloomberg, pas de données intraday, pas de conseil en investissement.
