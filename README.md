# MarketPulse — IF5 T07

Sur un an, **Microsoft (MSFT)** et **Alphabet (GOOGL)** ont-elles fait mieux que le **S&P 500 (^GSPC)** ?
MarketPulse récupère les prix, compare les trois séries et affiche le résultat dans un dashboard Dash.

Le cahier des charges complet est dans [docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md).

## Lancer le projet

Il faut Linux (ou WSL), Git et Python 3.12. Sur Ubuntu, le module `venv` s'installe avec `sudo apt install python3-venv`.

```bash
git clone https://github.com/TotocheVc/esilv-marketpulse-if5-t07.git
cd esilv-marketpulse-if5-t07
./scripts/run.sh
```

Le script crée l'environnement virtuel, installe les dépendances, lance les tests, puis démarre le dashboard.
Ouvrir ensuite http://127.0.0.1:8050. `Ctrl+C` arrête le serveur.

Pour faire la même chose étape par étape :

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m src.app.dashboard
```

## Données

Les prix viennent de Yahoo Finance (librairie `yfinance`, sans clé API) : clôtures ajustées quotidiennes, du 01/12/2025 au 30/11/2026.

| Source | Fichier | Utilisation |
|---|---|---|
| Échantillon hors ligne | `data/sample/prices_sample.csv` | Par défaut, sans connexion Internet |
| Yahoo Finance | `data/raw/prices.csv` (non versionné) | Utilisé dès que le fichier existe |

Pour télécharger les données, avec l'environnement virtuel activé :

```bash
python scripts/download_data.py
```

Supprimer `data/raw/prices.csv` pour revenir à l'échantillon.

Le dashboard affiche la source utilisée et le nombre de prix manquants par série. Si les données sont absentes ou insuffisantes, il affiche un message à la place du graphique.

## Tests et qualité

```bash
pytest -q
ruff check .
ruff format --check .
```

Les tests n'appellent pas Yahoo Finance. La CI GitHub Actions lance ces trois commandes à chaque Pull Request.

## Organisation du code

```
src/data/        téléchargement Yahoo, nettoyage, chargement des prix
src/analytics/   alignement des dates, base 100, performances, écarts avec l'indice
src/app/         dashboard Dash
scripts/         lancement (run.sh) et téléchargement des données
tests/           tests pytest, sans connexion Internet
data/sample/     échantillon hors ligne
```

## Limites connues

- **Dividendes :** MSFT et GOOGL sont en clôture ajustée (dividendes inclus), alors que `^GSPC` est un indice de prix sans dividendes. L'écart est d'environ 1 à 1,5 % par an en faveur des actions ; il n'est pas corrigé.
- **Dates :** seules les dates où les trois séries ont un prix sont gardées. Aucune valeur n'est inventée.
- **Période :** le dashboard affiche les 1, 3, 6 ou 12 derniers mois des données. La période téléchargée est fixée dans `src/data/config.py`.
- **Yahoo Finance :** `yfinance` n'est pas une API officielle et peut cesser de fonctionner. L'échantillon reste alors disponible.
- Le projet ne donne pas de conseil en investissement.
