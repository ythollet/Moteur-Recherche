from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import Mock

import pandas as pd
import pytest

from API.reddit import Reddit


@pytest.mark.parametrize("nom_auteur", ["auteur", None])
def test_collecte_reddit_hot_et_filtrage(tmp_path, monkeypatch, nom_auteur):
    monkeypatch.chdir(tmp_path)
    post = SimpleNamespace(
        id="unique", title="Budget", selftext="Saving for retirement. " * 10,
        url="https://reddit.com/unique",
        created_datetime=datetime.fromtimestamp(1700000000, tz=timezone.utc),
        author=SimpleNamespace(name=nom_auteur) if nom_auteur is not None else None,
        num_comments=4,
    )
    court = SimpleNamespace(id="court", selftext="[removed]")
    communaute = Mock()
    communaute.hot.return_value = [post, court]
    client = Mock()
    client.subreddit.return_value = communaute
    monkeypatch.setattr("API.reddit.praw.Reddit", Mock(return_value=client))

    Reddit.main_fetch_data()

    df = pd.read_csv(tmp_path / "RawData/reddit.csv", sep="\t")
    assert len(df) == 3
    auteur = df.loc[0, "auteur"]
    if nom_auteur is None:
        assert pd.isna(auteur)
    else:
        assert auteur == nom_auteur
    assert pd.to_datetime(df.loc[0, "date"]).timestamp() == 1700000000
    assert client.subreddit.call_count == 3
    communaute.hot.assert_called_with(limit=None)
    communaute.new.assert_not_called()
    communaute.top.assert_not_called()


def test_collecte_vide_conserve_le_csv(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    dossier = tmp_path / "RawData"
    dossier.mkdir()
    sauvegarde = dossier / "reddit.csv"
    sauvegarde.write_text("ancien corpus", encoding="utf-8")
    client = Mock()
    communaute = client.subreddit.return_value
    communaute.hot.return_value = []
    monkeypatch.setattr("API.reddit.praw.Reddit", Mock(return_value=client))

    with pytest.raises(ValueError, match="Aucun texte"):
        Reddit.main_fetch_data()

    assert sauvegarde.read_text(encoding="utf-8") == "ancien corpus"
