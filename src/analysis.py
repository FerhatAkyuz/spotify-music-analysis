"""
Spotify şarkı analizleri.

Fonksiyonlar `cleaning.to_tracks()` çıktısını (şarkı düzeyi) alır; aksi
belirtilmedikçe dosya yazmaz.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from src import config
from src.cleaning import popularity_groups


def overview(tracks: pd.DataFrame, rows: pd.DataFrame | None = None) -> dict:
    out = {
        "sarki": int(len(tracks)),
        "sanatci": int(tracks["track_artist"].nunique()),
        "album": int(tracks["track_album_id"].nunique()),
        "tur": int(tracks["playlist_genre"].nunique()),
        "alt_tur": int(tracks["playlist_subgenre"].nunique()),
        "en_eski_yil": int(tracks["release_year"].min()),
        "en_yeni_yil": int(tracks["release_year"].max()),
        "son_5_yil_orani": round(float((tracks["release_year"] >= 2015).mean() * 100), 1),
        "medyan_sure_dk": round(float(tracks["duration_min"].median()), 2),
        "medyan_tempo": round(float(tracks["tempo"].median()), 1),
        "ortalama_populerlik": round(float(tracks["track_popularity"].mean()), 1),
        "populerligi_sifir": int((tracks["track_popularity"] == 0).sum()),
        "coklu_turde_sarki": int((tracks["n_genres"] > 1).sum()),
        "majör_oran": round(float((tracks["mode"] == 1).mean() * 100), 1),
    }
    if rows is not None:
        out["calma_listesi"] = int(rows["playlist_id"].nunique())
    return out


# ---------------------------------------------------------------------------
# Tür analizleri
# ---------------------------------------------------------------------------
def genre_profiles(tracks: pd.DataFrame) -> pd.DataFrame:
    """Türlere göre ses özelliklerinin ortalaması ve şarkı sayısı."""
    cols = config.AUDIO_FEATURES + ["track_popularity"]
    out = tracks.groupby("playlist_genre")[cols].mean()
    out.insert(0, "sarki", tracks.groupby("playlist_genre").size())
    out = out.reindex(config.GENRES)
    out.index.name = "tur"
    return out.round(3)


def genre_feature_zscores(tracks: pd.DataFrame) -> pd.DataFrame:
    """Her tür ortalamasının genel ortalamadan kaç standart sapma uzak olduğu.

    Türleri farklı ölçekli özellikler (dB, BPM, 0-1) üzerinden
    karşılaştırılabilir kılar; radar ve ısı haritası grafiklerinde kullanılır.
    """
    feats = config.AUDIO_FEATURES
    means = tracks.groupby("playlist_genre")[feats].mean()
    z = (means - tracks[feats].mean()) / tracks[feats].std()
    return z.reindex(config.GENRES).round(2)


def subgenre_summary(tracks: pd.DataFrame) -> pd.DataFrame:
    out = tracks.groupby(["playlist_genre", "playlist_subgenre"]).agg(
        sarki=("track_id", "count"),
        populerlik=("track_popularity", "mean"),
        enerji=("energy", "mean"),
        dans=("danceability", "mean"),
        pozitiflik=("valence", "mean"),
        tempo=("tempo", "mean"),
    ).round(2)
    return out.sort_values("populerlik", ascending=False)


def genre_overlap(tracks: pd.DataFrame) -> pd.DataFrame:
    """Birden fazla türün listelerinde yer alan şarkılarda en sık tür kombinasyonları."""
    multi = tracks[tracks["n_genres"] > 1]
    out = multi["all_genres"].value_counts().head(10).to_frame("sarki")
    out.index.name = "turler"
    return out


# ---------------------------------------------------------------------------
# Popülerlik analizleri
# ---------------------------------------------------------------------------
def popularity_correlations(tracks: pd.DataFrame) -> pd.DataFrame:
    """Her ses özelliğinin popülerlikle Pearson ve Spearman korelasyonu."""
    d = tracks[tracks["track_popularity"] > 0]
    rows = []
    for f in config.AUDIO_FEATURES:
        sub = d[[f, "track_popularity"]].dropna()
        pr, pp = stats.pearsonr(sub[f], sub["track_popularity"])
        sr, _ = stats.spearmanr(sub[f], sub["track_popularity"])
        rows.append({"ozellik": f, "ozellik_tr": config.FEATURE_TR[f],
                     "pearson_r": pr, "spearman_r": sr, "p_degeri": pp})
    out = pd.DataFrame(rows).set_index("ozellik")
    return out.sort_values("pearson_r", key=np.abs, ascending=False).round(4)


def cohens_d(a: pd.Series, b: pd.Series) -> float:
    """İki grup arasındaki etki büyüklüğü (havuzlanmış standart sapma ile)."""
    a, b = a.dropna(), b.dropna()
    na, nb = len(a), len(b)
    pooled = np.sqrt(((na - 1) * a.var() + (nb - 1) * b.var()) / (na + nb - 2))
    return float((a.mean() - b.mean()) / pooled) if pooled else 0.0


def popular_vs_unpopular(tracks: pd.DataFrame) -> pd.DataFrame:
    """Üst %25 ile alt %25 popülerlikteki şarkıların özellik karşılaştırması.

    Mann-Whitney U testi (normal dağılım varsaymaz) ve Cohen's d etki büyüklüğü.
    """
    groups = popularity_groups(tracks)
    hi = tracks[groups == "Popüler"]
    lo = tracks[groups == "Az dinlenen"]
    rows = []
    for f in config.AUDIO_FEATURES:
        _, p = stats.mannwhitneyu(hi[f].dropna(), lo[f].dropna())
        d = cohens_d(hi[f], lo[f])
        rows.append({
            "ozellik": f, "ozellik_tr": config.FEATURE_TR[f],
            "populer_ort": hi[f].mean(), "az_dinlenen_ort": lo[f].mean(),
            "fark_yuzde": (hi[f].mean() / lo[f].mean() - 1) * 100 if lo[f].mean() else np.nan,
            "cohens_d": d, "p_degeri": p,
            "etki": "Büyük" if abs(d) >= 0.8 else "Orta" if abs(d) >= 0.5
            else "Küçük" if abs(d) >= 0.2 else "İhmal edilebilir",
        })
    out = pd.DataFrame(rows).set_index("ozellik")
    return out.sort_values("cohens_d", key=np.abs, ascending=False).round(4)


def popularity_by_genre(tracks: pd.DataFrame) -> pd.DataFrame:
    d = tracks[tracks["track_popularity"] > 0]
    out = d.groupby("playlist_genre")["track_popularity"].describe()[
        ["count", "mean", "25%", "50%", "75%"]]
    out.columns = ["sarki", "ortalama", "q1", "medyan", "q3"]
    out["populer_orani_yuzde"] = d.groupby("playlist_genre")["track_popularity"].apply(
        lambda s: (s >= 70).mean() * 100)
    out.index.name = "tur"
    return out.sort_values("ortalama", ascending=False).round(1)


def top_artists(tracks: pd.DataFrame, n: int = 15, min_tracks: int = 10,
                by: str = "count") -> pd.DataFrame:
    """En çok şarkısı olan veya (en az `min_tracks` şarkısı olanlar arasında) en popüler sanatçılar."""
    g = tracks.groupby("track_artist").agg(
        sarki=("track_id", "count"),
        ort_populerlik=("track_popularity", "mean"),
        ana_tur=("playlist_genre", lambda s: s.mode().iloc[0]),
    )
    if by == "popularity":
        g = g[g["sarki"] >= min_tracks].sort_values("ort_populerlik", ascending=False)
    else:
        g = g.sort_values(["sarki", "ort_populerlik"], ascending=False)
    g.index.name = "sanatci"
    return g.head(n).round(1)


# ---------------------------------------------------------------------------
# Zaman analizleri
# ---------------------------------------------------------------------------
def trends_by_decade(tracks: pd.DataFrame, min_tracks: int = 100) -> pd.DataFrame:
    """On yıllara göre ses özelliklerinin ortalaması."""
    cols = ["duration_min", "loudness", "energy", "acousticness", "danceability",
            "valence", "speechiness", "tempo"]
    g = tracks.groupby("release_decade")
    out = g[cols].mean()
    out.insert(0, "sarki", g.size())
    out = out[out["sarki"] >= min_tracks]
    out.index = [f"{int(d)}'ler" for d in out.index]
    out.index.name = "on_yil"
    return out.round(3)


def trends_by_year(tracks: pd.DataFrame, start: int = 1980, min_tracks: int = 30) -> pd.DataFrame:
    cols = ["duration_min", "loudness", "energy", "acousticness", "valence", "speechiness"]
    d = tracks[tracks["release_year"] >= start]
    g = d.groupby("release_year")
    out = g[cols].mean()
    out.insert(0, "sarki", g.size())
    out = out[out["sarki"] >= min_tracks]
    out.index = out.index.astype(int)
    out.index.name = "yil"
    return out.round(3)


def genre_share_by_decade(tracks: pd.DataFrame, min_tracks: int = 100) -> pd.DataFrame:
    """Veri setindeki şarkıların on yıllara göre tür dağılımı (%)."""
    ct = pd.crosstab(tracks["release_decade"], tracks["playlist_genre"], normalize="index") * 100
    counts = tracks["release_decade"].value_counts()
    ct = ct[ct.index.isin(counts[counts >= min_tracks].index)]
    ct = ct.reindex(columns=config.GENRES)
    ct.index = [f"{int(d)}'ler" for d in ct.index]
    return ct.round(1)


# ---------------------------------------------------------------------------
# Müzikal yapı
# ---------------------------------------------------------------------------
def key_mode_distribution(tracks: pd.DataFrame) -> pd.DataFrame:
    out = pd.crosstab(tracks["key_name"], tracks["mode_name"])
    out = out.reindex(config.KEY_NAMES).fillna(0).astype(int)
    out["toplam"] = out.sum(axis=1)
    out["pay_yuzde"] = (out["toplam"] / out["toplam"].sum() * 100).round(1)
    out.index.name = "ton"
    return out


def mode_by_genre(tracks: pd.DataFrame) -> pd.DataFrame:
    out = pd.crosstab(tracks["playlist_genre"], tracks["mode_name"], normalize="index") * 100
    out = out.reindex(config.GENRES)
    out.index.name = "tur"
    return out.round(1)


def tempo_summary(tracks: pd.DataFrame) -> pd.DataFrame:
    out = tracks.groupby("playlist_genre")["tempo"].describe()[["mean", "25%", "50%", "75%"]]
    out.columns = ["ortalama", "q1", "medyan", "q3"]
    out = out.reindex(config.GENRES)
    out.index.name = "tur"
    return out.round(1)


def mood_distribution(tracks: pd.DataFrame) -> pd.DataFrame:
    """Türlere göre ruh hali bölgelerinin dağılımı (%)."""
    order = ["Mutlu & Enerjik", "Gergin & Öfkeli", "Sakin & Huzurlu", "Hüzünlü & Durgun"]
    out = pd.crosstab(tracks["playlist_genre"], tracks["mood"], normalize="index") * 100
    out = out.reindex(index=config.GENRES, columns=order).fillna(0)
    out.loc["genel"] = tracks["mood"].value_counts(normalize=True).reindex(order) * 100
    out.index.name = "tur"
    return out.round(1)


def feature_correlation_matrix(tracks: pd.DataFrame) -> pd.DataFrame:
    cols = config.AUDIO_FEATURES + ["track_popularity"]
    return tracks[cols].corr().round(3)


def strongest_correlations(tracks: pd.DataFrame, n: int = 8) -> pd.DataFrame:
    corr = feature_correlation_matrix(tracks)
    pairs = []
    cols = corr.columns
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            pairs.append({"ozellik_1": cols[i], "ozellik_2": cols[j], "r": corr.iloc[i, j]})
    out = pd.DataFrame(pairs)
    return out.reindex(out["r"].abs().sort_values(ascending=False).index).head(n).reset_index(
        drop=True)
