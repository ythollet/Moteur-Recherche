from io import BytesIO
from urllib.parse import parse_qs, urlparse

import pandas as pd
import pytest

from API.arxiv import Arxiv


def test_collecte_arxiv_requete_et_article_unique(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    xml = b'''<feed><entry>
        <id>https://arxiv.org/abs/1234.5678</id>
        <title>Household finance</title>
        <summary>A study of retirement saving.</summary>
        <published>2025-01-01T00:00:00Z</published>
        <author><name>Alice</name></author>
    </entry></feed>'''
    requetes = []

    def reponse_simulee(requete):
        requetes.append(requete)
        return BytesIO(xml)

    monkeypatch.setattr("API.arxiv.urllib.request.urlopen", reponse_simulee)
    Arxiv.fetch_data()

    parametres = parse_qs(urlparse(requetes[0].full_url).query)
    assert 'all:"personal finance"' in parametres["search_query"][0]
    assert ' OR all:"retirement planning"' in parametres["search_query"][0]
    df = pd.read_csv(tmp_path / "RawData/arxiv.csv", sep="\t")
    assert len(df) == 1
    assert df.loc[0, "titre"] == "Household finance"
    assert df.loc[0, "list_auteurs"] == "['Alice']"


def test_collecte_arxiv_vide_conserve_le_csv(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    dossier = tmp_path / "RawData"
    dossier.mkdir()
    sauvegarde = dossier / "arxiv.csv"
    sauvegarde.write_text("ancien corpus", encoding="utf-8")
    monkeypatch.setattr(
        "API.arxiv.urllib.request.urlopen",
        lambda requete: BytesIO(b"<feed><title>Recherche vide</title></feed>"),
    )

    with pytest.raises(ValueError, match="Aucun article"):
        Arxiv.fetch_data()

    assert sauvegarde.read_text(encoding="utf-8") == "ancien corpus"
