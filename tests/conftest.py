import numpy as np
import pandas as pd
import pytest

from src import config
from src.cleaning import clean, to_tracks
from src.data_loader import load_raw

BASE = {
    "track_artist": "Artist", "track_album_id": "alb", "track_album_name": "Album",
    "track_album_release_date": "2019-06-14", "track_popularity": 50,
    "playlist_name": "Playlist", "playlist_id": "pl1", "playlist_genre": "pop",
    "playlist_subgenre": "dance pop", "danceability": 0.6, "energy": 0.7, "key": 0,
    "loudness": -6.0, "mode": 1, "speechiness": 0.05, "acousticness": 0.1,
    "instrumentalness": 0.0, "liveness": 0.1, "valence": 0.5, "tempo": 120.0,
    "duration_ms": 210_000,
}


def make_raw(rows: list[dict]) -> pd.DataFrame:
    data = []
    for i, r in enumerate(rows):
        row = {"track_id": f"t{i}", "track_name": f"Song {i}", **BASE, **r}
        data.append(row)
    return pd.DataFrame(data)[config.EXPECTED_COLUMNS]


@pytest.fixture
def synthetic_tracks() -> pd.DataFrame:
    """Türleri ses özellikleriyle net biçimde ayrışan küçük sentetik veri."""
    rng = np.random.default_rng(0)
    profiles = {
        "edm": dict(energy=0.9, instrumentalness=0.6, valence=0.3, speechiness=0.05),
        "rap": dict(energy=0.6, instrumentalness=0.0, valence=0.5, speechiness=0.35),
        "rock": dict(energy=0.8, instrumentalness=0.05, valence=0.5, speechiness=0.04,
                     danceability=0.4),
    }
    rows = []
    for genre, prof in profiles.items():
        for _ in range(60):
            r = {k: float(np.clip(v + rng.normal(0, 0.04), 0, 1)) for k, v in prof.items()}
            r.update(playlist_genre=genre, track_popularity=int(rng.integers(1, 100)))
            rows.append(r)
    df = make_raw(rows)
    df["track_id"] = [f"id{i}" for i in range(len(df))]
    df["track_name"] = [f"{g}_{i}" for i, g in enumerate(df["playlist_genre"])]
    return to_tracks(clean(df))


@pytest.fixture(scope="session")
def full_tracks() -> pd.DataFrame:
    if not config.RAW_DATA_PATH.exists():
        pytest.skip("Ham veri bulunamadı")
    return to_tracks(clean(load_raw()))
