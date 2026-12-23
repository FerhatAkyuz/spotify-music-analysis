"""
İçerik tabanlı şarkı öneri motoru.

Her şarkı, standartlaştırılmış ses özelliklerinden oluşan bir vektörle
temsil edilir. Bir şarkıya en çok benzeyen şarkılar kosinüs benzerliği
ile bulunur. Dinleme geçmişi gerektirmez; sadece şarkının "nasıl
duyulduğuna" bakar.

Kullanım:
    rec = SongRecommender.fit(tracks)
    rec.recommend("Blinding Lights", n=10)
    rec.recommend_from_features(energy=0.9, valence=0.8, danceability=0.8)
"""
from __future__ import annotations

import re
from dataclasses import dataclass

import numpy as np
import pandas as pd

from src import config

# Öneride kullanılan özellikler ve ağırlıkları (tür hissini en çok belirleyenler daha ağır)
FEATURE_WEIGHTS = {
    "danceability": 1.2, "energy": 1.2, "valence": 1.2, "acousticness": 1.0,
    "speechiness": 1.0, "instrumentalness": 0.8, "liveness": 0.4, "loudness": 0.8,
    "tempo": 0.8, "duration_min": 0.3,
}


def base_title(title: str) -> str:
    """'Despacito - Remix', 'Despacito (feat. X)' -> 'despacito' (sürüm eklerini atar)."""
    t = str(title).lower()
    t = re.split(r"\s[-–(\[]", t, maxsplit=1)[0]
    return t.strip()


class SongNotFoundError(KeyError):
    """Aranan şarkı veri setinde bulunamadığında fırlatılır."""


@dataclass
class SongRecommender:
    tracks: pd.DataFrame
    matrix: np.ndarray          # satırları birim uzunluğa normalize edilmiş özellik matrisi
    means: pd.Series
    stds: pd.Series
    weights: np.ndarray

    # ------------------------------------------------------------------ kurulum
    @classmethod
    def fit(cls, tracks: pd.DataFrame,
            weights: dict[str, float] | None = None) -> "SongRecommender":
        weights = weights or FEATURE_WEIGHTS
        feats = list(weights)
        d = tracks.dropna(subset=feats).reset_index(drop=True)
        means, stds = d[feats].mean(), d[feats].std().replace(0, 1)
        w = np.array([weights[f] for f in feats])
        z = ((d[feats] - means) / stds).to_numpy() * w
        norms = np.linalg.norm(z, axis=1, keepdims=True)
        norms[norms == 0] = 1
        return cls(tracks=d, matrix=z / norms, means=means, stds=stds, weights=w)

    @property
    def features(self) -> list[str]:
        return list(self.means.index)

    # ------------------------------------------------------------------ arama
    def find(self, title: str, artist: str | None = None) -> int:
        """Başlığa (ve isteğe bağlı sanatçıya) göre şarkının satır numarasını bulur.

        Önce birebir eşleşme, yoksa içeren eşleşme aranır; birden fazla
        sonuç varsa en popüler olan seçilir.
        """
        names = self.tracks["track_name"].str.lower()
        mask = names == title.lower()
        if not mask.any():
            mask = names.str.contains(title.lower(), regex=False, na=False)
        if artist:
            mask &= self.tracks["track_artist"].str.lower().str.contains(
                artist.lower(), regex=False, na=False)
        if not mask.any():
            raise SongNotFoundError(f"'{title}' bulunamadı.")
        return int(self.tracks.loc[mask, "track_popularity"].idxmax())

    def _top_similar(self, vector: np.ndarray, n: int, exclude: set[int],
                     same_genre: str | None, min_popularity: int,
                     seed_key: tuple[str, str] | None = None) -> pd.DataFrame:
        scores = self.matrix @ vector
        order = np.argsort(-scores)
        seen_titles: set[tuple[str, str]] = {seed_key} if seed_key else set()
        picks = []
        for idx in order:
            if idx in exclude:
                continue
            row = self.tracks.iloc[idx]
            if same_genre and row["playlist_genre"] != same_genre:
                continue
            if row["track_popularity"] < min_popularity:
                continue
            key = (base_title(row["track_name"]), str(row["track_artist"]).lower())
            if key in seen_titles:  # aynı şarkının remix / farklı sürümlerini atla
                continue
            seen_titles.add(key)
            picks.append((idx, scores[idx]))
            if len(picks) == n:
                break
        idxs = [i for i, _ in picks]
        out = self.tracks.iloc[idxs][["track_name", "track_artist", "playlist_genre",
                                      "track_popularity", "release_year"]].copy()
        out.insert(0, "benzerlik", [round(float(s), 3) for _, s in picks])
        out.index = range(1, len(out) + 1)
        return out

    # ------------------------------------------------------------------ öneri
    def recommend(self, title: str, artist: str | None = None, n: int = 10,
                  same_genre: bool = False, min_popularity: int = 0) -> pd.DataFrame:
        """Verilen şarkıya ses olarak en çok benzeyen n şarkı."""
        idx = self.find(title, artist)
        seed = self.tracks.iloc[idx]
        exclude = set(self.tracks.index[
            (self.tracks["track_name"].str.lower() == str(seed["track_name"]).lower())
            & (self.tracks["track_artist"] == seed["track_artist"])])
        seed_key = (base_title(seed["track_name"]), str(seed["track_artist"]).lower())
        return self._top_similar(self.matrix[idx], n, exclude | {idx},
                                 seed["playlist_genre"] if same_genre else None,
                                 min_popularity, seed_key)

    def recommend_from_features(self, n: int = 10, min_popularity: int = 50,
                                **targets: float) -> pd.DataFrame:
        """'Bana enerjik ve mutlu bir şey öner' gibi hedef özelliklerden öneri.

        Verilmeyen özellikler ortalama (0) kabul edilir.
        """
        unknown = set(targets) - set(self.features)
        if unknown:
            raise ValueError(f"Bilinmeyen özellik(ler): {unknown}")
        z = np.zeros(len(self.features))
        for i, f in enumerate(self.features):
            if f in targets:
                z[i] = (targets[f] - self.means[f]) / self.stds[f]
        v = z * self.weights
        v = v / (np.linalg.norm(v) or 1)
        return self._top_similar(v, n, set(), None, min_popularity)

    def explain(self, title: str, other: str) -> pd.DataFrame:
        """İki şarkının özelliklerini yan yana gösterir (neden benzer/farklı?)."""
        a = self.tracks.iloc[self.find(title)]
        b = self.tracks.iloc[self.find(other)]
        out = pd.DataFrame({
            "ozellik": [config.FEATURE_TR.get(f, f) for f in self.features],
            str(a["track_name"]): [a[f] for f in self.features],
            str(b["track_name"]): [b[f] for f in self.features],
        }).set_index("ozellik")
        return out.round(3)
