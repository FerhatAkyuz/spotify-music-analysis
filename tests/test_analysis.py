"""Analizler, model, öneri motoru ve kümeleme."""
import numpy as np
import pandas as pd
import pytest

from src import analysis, config
from src.clustering import cluster_tracks
from src.model import train_genre_model
from src.recommender import SongNotFoundError, SongRecommender, base_title


# --- İstatistik ------------------------------------------------------------------
def test_cohens_d_known_value():
    a, b = pd.Series([2.0, 4, 6, 8]), pd.Series([1.0, 3, 5, 7])
    assert analysis.cohens_d(a, b) == pytest.approx(1 / a.std())


def test_genre_profiles_and_zscores(synthetic_tracks):
    prof = analysis.genre_profiles(synthetic_tracks)
    assert prof.loc["edm", "instrumentalness"] > prof.loc["rap", "instrumentalness"]
    z = analysis.genre_feature_zscores(synthetic_tracks)
    assert z.loc["rap", "speechiness"] > 0 > z.loc["rock", "speechiness"]


def test_mood_distribution_rows_sum_to_100(full_tracks):
    mood = analysis.mood_distribution(full_tracks)
    assert np.allclose(mood.sum(axis=1), 100, atol=0.2)


def test_popular_vs_unpopular_effects_are_small(full_tracks):
    res = analysis.popular_vs_unpopular(full_tracks)
    assert (res["cohens_d"].abs() < 0.5).all()
    assert res.index[0] == "instrumentalness"


def test_loudness_war(full_tracks):
    dec = analysis.trends_by_decade(full_tracks)
    assert dec.loc["2010'ler", "loudness"] > dec.loc["1980'ler", "loudness"] + 2
    assert dec.loc["2010'ler", "duration_min"] < dec.loc["1980'ler", "duration_min"]


def test_key_mode_totals(full_tracks):
    km = analysis.key_mode_distribution(full_tracks)
    assert km["toplam"].sum() == len(full_tracks)
    assert km["pay_yuzde"].sum() == pytest.approx(100, abs=0.2)


def test_strongest_correlation_is_energy_loudness(full_tracks):
    top = analysis.strongest_correlations(full_tracks, 1).iloc[0]
    assert {top["ozellik_1"], top["ozellik_2"]} == {"energy", "loudness"}


# --- Model ---------------------------------------------------------------------
def test_genre_model_learns_separable_data(synthetic_tracks):
    res = train_genre_model(synthetic_tracks, n_estimators=50)
    assert res.accuracy > 0.9 > res.baseline_accuracy
    assert res.importance.index[0] in {"speechiness", "instrumentalness", "danceability"}


def test_genre_model_full(full_tracks):
    res = train_genre_model(full_tracks, n_estimators=60)
    assert res.accuracy > res.baseline_accuracy * 2
    assert np.allclose(res.confusion.sum(axis=1), 100, atol=0.5)


# --- Öneri motoru ----------------------------------------------------------------
@pytest.mark.parametrize("title,expected", [
    ("Despacito - Remix", "despacito"), ("Song (feat. X)", "song"),
    ("Bohemian Rhapsody - 2011 Mix", "bohemian rhapsody"), ("Plain", "plain"),
])
def test_base_title(title, expected):
    assert base_title(title) == expected


def test_recommender_prefers_same_profile(synthetic_tracks):
    rec = SongRecommender.fit(synthetic_tracks)
    seed = synthetic_tracks[synthetic_tracks["playlist_genre"] == "rap"]["track_name"].iloc[0]
    out = rec.recommend(seed, n=10)
    assert len(out) == 10
    assert (out["playlist_genre"] == "rap").mean() >= 0.9
    assert seed not in out["track_name"].values
    assert out["benzerlik"].is_monotonic_decreasing


def test_recommender_from_features(synthetic_tracks):
    rec = SongRecommender.fit(synthetic_tracks)
    out = rec.recommend_from_features(n=5, min_popularity=0, instrumentalness=0.7, energy=0.95)
    assert (out["playlist_genre"] == "edm").all()
    with pytest.raises(ValueError):
        rec.recommend_from_features(happiness=1.0)


def test_recommender_not_found(synthetic_tracks):
    with pytest.raises(SongNotFoundError):
        SongRecommender.fit(synthetic_tracks).find("yok böyle bir şarkı")


def test_recommender_excludes_versions_of_seed(full_tracks):
    out = SongRecommender.fit(full_tracks).recommend("Despacito", "Luis Fonsi", n=10)
    assert not out["track_name"].str.lower().str.startswith("despacito").any()


# --- Kümeleme -------------------------------------------------------------------
def test_clustering_finds_three_groups(synthetic_tracks):
    res = cluster_tracks(synthetic_tracks, k_range=range(2, 6), sample=1000)
    assert res.k == 3
    assert res.profiles["sarki"].sum() == len(synthetic_tracks)
    assert np.allclose(res.genre_mix.sum(axis=1), 100, atol=0.2)
    assert len(res.explained_variance) == 2
