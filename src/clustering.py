"""
Müzik haritası: türlerden bağımsız ses kümeleri.

Çalma listesi türleri (pop, rap, ...) insanların koyduğu etiketlerdir.
Burada sadece ses özelliklerine bakarak şarkıları K-Means ile kümeliyor,
kümelerin hangi türlerden oluştuğunu ve 2 boyutlu PCA haritasını
çıkarıyoruz. Küme sayısı silhouette skoruna göre seçilir.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

from src import config

CLUSTER_FEATURES = ["danceability", "energy", "speechiness", "acousticness",
                    "instrumentalness", "valence", "loudness", "tempo"]


@dataclass
class ClusterResult:
    k: int
    silhouette_by_k: pd.Series
    labels: pd.Series
    names: dict[int, str]
    profiles: pd.DataFrame
    genre_mix: pd.DataFrame
    coords: pd.DataFrame
    explained_variance: list[float]
    loadings: pd.DataFrame


def _name_cluster(z: pd.Series) -> str:
    """Kümenin standart skor profilinden okunabilir bir isim üretir."""
    traits = []
    if z["instrumentalness"] > 1:
        traits.append("Enstrümantal")
    if z["speechiness"] > 1:
        traits.append("Sözlü / Rap")
    if z["acousticness"] > 1:
        traits.append("Akustik")
    if z["energy"] > 0.5 and z["loudness"] > 0.3:
        traits.append("Yüksek enerjili")
    elif z["energy"] < -0.5:
        traits.append("Sakin")
    if z["valence"] > 0.5:
        traits.append("Neşeli")
    elif z["valence"] < -0.5:
        traits.append("Karanlık")
    if z["danceability"] > 0.5:
        traits.append("Dans")
    if z["tempo"] > 0.8:
        traits.append("Hızlı")
    return " · ".join(traits[:3]) or "Ana akım"


def cluster_tracks(tracks: pd.DataFrame, k_range: range = range(3, 9),
                   k: int | None = None, sample: int = 6000,
                   seed: int = config.RANDOM_SEED) -> ClusterResult:
    d = tracks.dropna(subset=CLUSTER_FEATURES).reset_index(drop=True)
    X = StandardScaler().fit_transform(d[CLUSTER_FEATURES])
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(X), size=min(sample, len(X)), replace=False)

    sil = {}
    for kk in k_range:
        km = KMeans(n_clusters=kk, n_init=5, random_state=seed).fit(X[idx])
        sil[kk] = silhouette_score(X[idx], km.labels_)
    silhouette_by_k = pd.Series(sil, name="silhouette").round(4)
    silhouette_by_k.index.name = "k"
    k = k or int(silhouette_by_k.idxmax())

    km = KMeans(n_clusters=k, n_init=10, random_state=seed).fit(X)
    labels = pd.Series(km.labels_, index=d.index, name="cluster")

    z = pd.DataFrame(km.cluster_centers_, columns=CLUSTER_FEATURES)
    names = {i: f"{i + 1}. {_name_cluster(z.loc[i])}" for i in z.index}

    profiles = d.groupby(labels)[CLUSTER_FEATURES + ["track_popularity"]].mean()
    profiles.insert(0, "sarki", labels.value_counts().sort_index())
    profiles.index = [names[i] for i in profiles.index]
    profiles.index.name = "kume"

    mix = pd.crosstab(labels.map(names), d["playlist_genre"], normalize="index") * 100
    mix = mix.reindex(columns=config.GENRES)
    mix.index.name = "kume"

    pca = PCA(n_components=2, random_state=seed).fit(X)
    pc = pca.transform(X)
    coords = pd.DataFrame({
        "pc1": pc[:, 0], "pc2": pc[:, 1], "cluster": labels.map(names),
        "track_name": d["track_name"], "track_artist": d["track_artist"],
        "playlist_genre": d["playlist_genre"], "track_popularity": d["track_popularity"],
    })
    loadings = pd.DataFrame(pca.components_.T, index=CLUSTER_FEATURES,
                            columns=["PC1", "PC2"]).round(3)

    return ClusterResult(
        k=k, silhouette_by_k=silhouette_by_k, labels=labels, names=names,
        profiles=profiles.round(3), genre_mix=mix.round(1), coords=coords,
        explained_variance=[round(float(v), 4) for v in pca.explained_variance_ratio_],
        loadings=loadings,
    )
