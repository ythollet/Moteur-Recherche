# Moteur de recherche sur la finance personnelle

Une même requête permet d’explorer des discussions Reddit et des résumés d’articles scientifiques d’arXiv. Le moteur, écrit en Python, indexe les textes avec TF-IDF et classe les documents par similarité cosinus. L’interface Streamlit permet de filtrer les résultats par source et d’ouvrir chaque publication.

Dans l’exemple ci-dessous, la recherche **ETF** porte sur **3 268 documents**. Les cinq premiers résultats proviennent de Reddit, alors que les deux sources sont sélectionnées.

![Recherche ETF dans Streamlit sur 3 268 documents, avec les cinq publications les mieux classées et leur score de similarité](docs/recherche-etf.webp)

## Comment fonctionne la recherche ?

1. Le moteur construit une matrice creuse TF-IDF à partir des textes du corpus et précalcule la norme de chaque document.
2. Il projette la requête dans le même vocabulaire, calcule les similarités cosinus et applique le filtre de source avant de retenir les premiers résultats. Une requête composée uniquement de mots inconnus donne des scores nuls.
3. Sous les résultats, un graphique présente les 5 à 30 mots de poids TF-IDF moyen le plus élevé pour la source choisie. Il décrit le vocabulaire de cette source indépendamment de la requête.

[Implémentation du classement](SearchEngine/class_search_engine.py) · [Interface Streamlit](app.py)

## Lancer l’application

Depuis la racine du dépôt, installer les dépendances avec Python 3.13 et uv.

```shell
uv sync --locked
```

**Préparer le corpus.** Streamlit lit le fichier local `CorpusData/corpus_finance.csv`. Si tu disposes déjà de cette sauvegarde, place-la à cet emplacement. Pour la créer après un clonage, utilise les fichiers bruts `RawData/reddit.csv` et `RawData/arxiv.csv`, ou laisse le programme interroger les API pour les fichiers manquants. La collecte Reddit nécessite les variables `CLIENT_ID`, `CLIENT_SECRET` et `USER_AGENT` dans un fichier local `.env`.

```shell
uv run python -c "from dotenv import load_dotenv; from Corpus.corpus import Corpus; load_dotenv('.env'); Corpus('corpus_finance').load()"
```

Une fois le corpus prêt, lancer Streamlit puis ouvrir [localhost:8501](http://localhost:8501).

```shell
uv run streamlit run app.py
```

**Avec Docker Compose**, préparer le corpus avant de construire l’image. Cette commande démarre uniquement Streamlit.

```shell
docker compose up -d --build streamlit
```

Pour consulter les journaux, utiliser `docker compose logs streamlit`. Pour arrêter l’application, utiliser `docker compose stop streamlit`. La commande `docker compose up -d --build` démarre également JupyterLab sur le port 8888.

## Renouveler les données

| Source | Textes collectés | Sélection |
| --- | --- | --- |
| Reddit | Publications de `personalfinance`, `financialindependence` et `Bogleheads` | Publications populaires d’au moins 100 caractères, dans les limites de l’API. Les republications sont conservées. |
| arXiv | Résumés d’articles scientifiques | Jusqu’à 1 000 articles classés par pertinence pour onze expressions reliées par `OR`, dont la retraite, l’endettement et le choix de portefeuille. |

Depuis un notebook ouvert à la racine, exécuter l’appel correspondant à la source à renouveler. Chaque collecte réussie remplace son fichier dans `RawData/`.

```python
from dotenv import load_dotenv
from API.reddit import Reddit
from API.arxiv import Arxiv

load_dotenv(".env")
Reddit.main_fetch_data()
Arxiv.fetch_data()
```

Pour utiliser les nouvelles données, renommer l’ancienne sauvegarde `CorpusData/corpus_finance.csv`, puis relancer la commande de préparation dans une nouvelle session. Redémarrer Streamlit pour actualiser son cache ou reconstruire l’image si l’application tourne sous Docker.

## Vérifier le moteur

```shell
uv run python -m pytest -v
```

Les tests du classement utilisent trois documents fictifs. Ils vérifient les matrices TF et TF-IDF, les scores cosinus attendus, l’ordre des résultats et le filtrage par source. La suite couvre également la sauvegarde et le rechargement du corpus. [Consulter les tests](tests/).

Les versions des dépendances sont fixées dans `uv.lock`. Pour actualiser l’export destiné à pip après une modification du verrou, utiliser `uv export --frozen --no-dev --no-emit-project --output-file requirements.txt`.
