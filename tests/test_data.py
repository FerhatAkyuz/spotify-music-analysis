"""Veri doğrulama, temizleme ve tekilleştirme."""
import numpy as np
import pandas as pd
import pytest

from src import config
from src.cleaning import clean, mood_quadrant, parse_release_date, popularity_groups, to_tracks
from src.data_loader import DataValidationError, validate
from tests.conftest import make_raw


def test_validate_accepts_valid():
    validate(make_raw([{}]))


@pytest.mark.parametrize("override,message", [
    ({"energy": 1.5}, "energy"), ({"track_popularity": 120}, "popularity"),
    ({"mode": 2}, "key/mode"), ({"duration_ms": 0}, "duration_ms"),
])
def test_validate_rejects(override, message):
    with pytest.raises(DataValidationError, match=message):
        validate(make_raw([override]))


def test_validate_missing_column():
    with pytest.raises(DataValidationError, match="Eksik"):
        validate(make_raw([{}]).drop(columns="valence"))


def test_parse_release_date_precisions():
    out = parse_release_date(pd.Series(["2019-06-14", "2012-03", "1985"]))
    assert out["release_year"].tolist() == [2019, 2012, 1985]
    assert out["date_precision"].tolist() == ["gün", "ay", "yıl"]


def test_mood_quadrant():
    v = pd.Series([0.9, 0.1, 0.9, 0.1])
    e = pd.Series([0.9, 0.9, 0.1, 0.1])
    assert mood_quadrant(v, e).tolist() == [
        "Mutlu & Enerjik", "Gergin & Öfkeli", "Sakin & Huzurlu", "Hüzünlü & Durgun"]


def test_clean_features():
    df = clean(make_raw([{"duration_ms": 180_000, "key": 1, "mode": 0, "tempo": 0},
                         {"track_name": None}]))
    assert len(df) == 1                      # adı olmayan satır çıkarıldı
    assert df.loc[0, "duration_min"] == 3.0
    assert df.loc[0, "key_name"] == "C♯/D♭"
    assert df.loc[0, "mode_name"] == "Minör"
    assert np.isnan(df.loc[0, "tempo"])      # tempo=0 ölçüm hatası
    assert df.loc[0, "release_decade"] == 2010


def test_to_tracks_deduplicates_and_counts_genres():
    raw = make_raw([
        {"playlist_genre": "pop", "playlist_id": "a"},
        {"playlist_genre": "edm", "playlist_id": "b"},
        {"playlist_genre": "pop", "playlist_id": "c"},
    ])
    raw["track_id"] = ["same", "same", "other"]
    tracks = to_tracks(clean(raw))
    assert len(tracks) == 2
    same = tracks.set_index("track_id").loc["same"]
    assert same["n_genres"] == 2 and same["n_playlists"] == 2
    assert same["all_genres"] == "edm, pop"
    assert same["playlist_genre"] == "pop"   # ilk görülen tür korunur


def test_popularity_groups_excludes_zero():
    tracks = pd.DataFrame({"track_popularity": [0, 10, 20, 30, 40, 50, 60, 70, 80]})
    groups = popularity_groups(tracks)
    assert pd.isna(groups.iloc[0])
    assert groups.iloc[-1] == "Popüler" and groups.iloc[1] == "Az dinlenen"


def test_full_dataset(full_tracks):
    assert len(full_tracks) == 28352
    assert full_tracks["track_id"].is_unique
    assert set(full_tracks["playlist_genre"]) == set(config.GENRES)
    assert full_tracks["release_year"].between(1950, 2020).all()
