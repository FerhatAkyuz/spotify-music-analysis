"""
Veri temizleme ve şarkı düzeyinde tabloya dönüştürme.

Ham veride bir şarkı birden fazla çalma listesinde yer alabildiği için aynı
`track_id` birden çok satırda görünür (32.833 satır, 28.356 benzersiz şarkı).
Analizlerin çoğu şarkı düzeyinde yapılır; tür bazlı analizlerde ise
şarkının ilk göründüğü çalma listesinin türü kullanılır.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import config


def parse_release_date(series: pd.Series) -> pd.DataFrame:
    """'2019-06-14', '2012-03' ve '1985' biçimlerini ayrıştırır.

    Dönen sütunlar: release_date (datetime), release_year (Int64),
    date_precision ('gün' / 'ay' / 'yıl').
    """
    text = series.astype("string").str.strip()
    precision = text.str.len().map({10: "gün", 7: "ay", 4: "yıl"})
    date = pd.to_datetime(text, format="mixed", errors="coerce")
    return pd.DataFrame({
        "release_date": date,
        "release_year": date.dt.year.astype("Int64"),
        "date_precision": precision,
    }, index=series.index)


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Türetilmiş sütunları ekler."""
    out = df.copy()
    out["duration_min"] = (out["duration_ms"] / 60_000).round(3)
    out["key_name"] = out["key"].map(dict(enumerate(config.KEY_NAMES)))
    out["mode_name"] = out["mode"].map(config.MODE_NAMES)
    dates = parse_release_date(out["track_album_release_date"])
    out[dates.columns] = dates
    out["release_decade"] = (out["release_year"] // 10 * 10).astype("Int64")
    out["mood"] = mood_quadrant(out["valence"], out["energy"])
    out["genre_tr"] = out["playlist_genre"].map(config.GENRE_TR)
    return out


def mood_quadrant(valence: pd.Series, energy: pd.Series,
                  t: float = config.MOOD_THRESHOLD) -> pd.Series:
    """Valence (pozitiflik) ve enerjiye göre dört ruh hali bölgesi."""
    conditions = [
        (valence >= t) & (energy >= t),
        (valence < t) & (energy >= t),
        (valence >= t) & (energy < t),
        (valence < t) & (energy < t),
    ]
    labels = ["Mutlu & Enerjik", "Gergin & Öfkeli", "Sakin & Huzurlu", "Hüzünlü & Durgun"]
    return pd.Series(np.select(conditions, labels, default=None), index=valence.index)


def clean(raw: pd.DataFrame) -> pd.DataFrame:
    """Satır düzeyinde temizlik (çalma listesi bilgisi korunur)."""
    out = raw.dropna(subset=["track_name", "track_artist"]).copy()
    for col in ["track_name", "track_artist", "track_album_name", "playlist_name"]:
        out[col] = out[col].astype("string").str.strip()
    # tempo = 0 ölçüm hatasıdır (sessiz kayıt / ara parça)
    out.loc[out["tempo"] == 0, "tempo"] = np.nan
    return add_features(out).reset_index(drop=True)


def to_tracks(df: pd.DataFrame) -> pd.DataFrame:
    """Her şarkı tek satır olacak şekilde tekilleştirir.

    `n_genres`: şarkının yer aldığı farklı tür sayısı,
    `n_playlists`: yer aldığı çalma listesi sayısı.
    """
    extra = df.groupby("track_id").agg(
        n_playlists=("playlist_id", "nunique"),
        n_genres=("playlist_genre", "nunique"),
        all_genres=("playlist_genre", lambda s: ", ".join(sorted(set(s)))),
    )
    tracks = df.drop_duplicates("track_id", keep="first").set_index("track_id")
    tracks = tracks.join(extra).reset_index()
    return tracks


def popularity_groups(tracks: pd.DataFrame, exclude_zero: bool = True) -> pd.Series:
    """Popülerliği yüzdelik dilimlere göre 'Popüler' / 'Orta' / 'Az dinlenen' olarak etiketler.

    Popülerliği 0 olan şarkılar genellikle Spotify'da artık bulunmayan veya
    farklı bir sürümle değiştirilmiş kayıtlardır; varsayılan olarak hariç tutulur.
    """
    keep = tracks["track_popularity"] > 0 if exclude_zero else pd.Series(True, index=tracks.index)
    pop = tracks["track_popularity"].where(keep)
    hi = pop.quantile(config.POPULAR_QUANTILE)
    lo = pop.quantile(config.UNPOPULAR_QUANTILE)
    labels = np.where(pop >= hi, "Popüler", np.where(pop <= lo, "Az dinlenen", "Orta"))
    return pd.Series(labels, index=tracks.index).where(pop.notna())
