"""
Statik grafikler (PNG) ve özet dashboard.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker as mticker  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402

from src import analysis, config  # noqa: E402
from src.clustering import ClusterResult  # noqa: E402
from src.model import GenreModelResult  # noqa: E402

GC = config.GENRE_COLORS
GT = config.GENRE_TR


def _style() -> None:
    sns.set_theme(style="whitegrid")
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.edgecolor": config.GRID_COLOR,
        "axes.labelcolor": config.TEXT_SECONDARY,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.titlecolor": config.TEXT_PRIMARY,
        "axes.titlelocation": "left",
        "xtick.color": config.TEXT_SECONDARY,
        "ytick.color": config.TEXT_SECONDARY,
        "grid.color": config.GRID_COLOR,
        "axes.grid.axis": "y",
        "axes.spines.top": False,
        "axes.spines.right": False,
    })


# ---------------------------------------------------------------------------
# Türler
# ---------------------------------------------------------------------------
def plot_genre_radar(tracks: pd.DataFrame, ax: plt.Axes) -> None:
    """Türlerin 0-1 ses özellikleri profili (radar)."""
    feats = ["danceability", "energy", "valence", "acousticness", "speechiness",
             "instrumentalness", "liveness"]
    prof = tracks.groupby("playlist_genre")[feats].mean().reindex(config.GENRES)
    angles = np.linspace(0, 2 * np.pi, len(feats), endpoint=False).tolist()
    angles += angles[:1]
    for genre, row in prof.iterrows():
        vals = row.tolist() + row.tolist()[:1]
        ax.plot(angles, vals, color=GC[genre], lw=2, label=GT[genre])
        ax.fill(angles, vals, color=GC[genre], alpha=0.06)
    ax.set_xticks(angles[:-1], [config.FEATURE_TR[f].split(" (")[0] for f in feats], fontsize=9)
    ax.set_ylim(0, 0.85)
    ax.set_yticks([0.2, 0.4, 0.6, 0.8], [])
    ax.set_title("Türlerin Ses Profili", pad=18)
    ax.legend(loc="center left", bbox_to_anchor=(1.25, 0.5), frameon=False, fontsize=9)


def plot_genre_heatmap(tracks: pd.DataFrame, ax: plt.Axes) -> None:
    z = analysis.genre_feature_zscores(tracks)
    z.index = [GT[g] for g in z.index]
    z.columns = [config.FEATURE_TR[c].split(" (")[0] for c in z.columns]
    sns.heatmap(z, ax=ax, cmap="RdBu_r", center=0, vmin=-1, vmax=1, annot=True, fmt=".1f",
                linewidths=0.5, linecolor="white", annot_kws={"fontsize": 8.5},
                cbar_kws={"label": "Ortalamadan sapma (std)"})
    ax.tick_params(axis="x", rotation=35, labelsize=8.5)
    ax.tick_params(axis="y", rotation=0)
    for lbl in ax.get_xticklabels():
        lbl.set_horizontalalignment("right")
    ax.set_title("Her Tür Ortalamadan Ne Kadar Farklı?")


def plot_feature_distributions(tracks: pd.DataFrame, axes: np.ndarray) -> None:
    feats = ["danceability", "energy", "valence", "acousticness", "speechiness", "tempo"]
    for ax, f in zip(axes.flat, feats):
        for g in config.GENRES:
            sns.kdeplot(tracks.loc[tracks["playlist_genre"] == g, f].dropna(), ax=ax,
                        color=GC[g], lw=1.6, label=GT[g], cut=0)
        ax.set_title(config.FEATURE_TR[f], fontsize=11)
        ax.set_xlabel("")
        ax.set_ylabel("")
        ax.set_yticks([])
    axes.flat[0].legend(frameon=False, fontsize=8)


def plot_mood(tracks: pd.DataFrame, ax: plt.Axes) -> None:
    mood = analysis.mood_distribution(tracks)
    mood.index = [GT.get(i, "Genel") for i in mood.index]
    colors = ["#f2a600", "#ec4647", "#00b894", "#257de0"]
    left = np.zeros(len(mood))
    for col, color in zip(mood.columns, colors):
        ax.barh(mood.index, mood[col], left=left, color=color, label=col, height=0.62)
        for i, (lv, v) in enumerate(zip(left, mood[col])):
            if v >= 6:
                ax.text(lv + v / 2, i, f"{v:.0f}", ha="center", va="center", fontsize=8.5,
                        color="white", weight="bold")
        left += mood[col].values
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter(decimals=0))
    ax.set_title("Ruh Hali: Pozitiflik × Enerji")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=4, frameon=False,
              fontsize=8.5)


def plot_valence_energy(tracks: pd.DataFrame, ax: plt.Axes) -> None:
    sample = tracks.sample(min(4000, len(tracks)), random_state=config.RANDOM_SEED)
    for g in config.GENRES:
        s = sample[sample["playlist_genre"] == g]
        ax.scatter(s["valence"], s["energy"], s=6, alpha=0.35, color=GC[g], label=GT[g])
    ax.axhline(0.5, color=config.TEXT_SECONDARY, lw=0.8, ls="--")
    ax.axvline(0.5, color=config.TEXT_SECONDARY, lw=0.8, ls="--")
    for x, y, t in [(0.98, 0.99, "Mutlu & Enerjik"), (0.02, 0.99, "Gergin & Öfkeli"),
                    (0.98, 0.02, "Sakin & Huzurlu"), (0.02, 0.02, "Hüzünlü & Durgun")]:
        ax.text(x, y, t, transform=ax.transAxes, ha="right" if x > 0.5 else "left",
                va="top" if y > 0.5 else "bottom", fontsize=9, weight="bold",
                color=config.TEXT_SECONDARY)
    ax.set_xlabel("Pozitiflik (valence)")
    ax.set_ylabel("Enerji")
    ax.grid(axis="x", visible=True)
    ax.set_title("Şarkıların Ruh Hali Haritası")
    ax.legend(frameon=False, fontsize=8, markerscale=3, loc="upper center", ncol=6,
              bbox_to_anchor=(0.5, -0.08))


# ---------------------------------------------------------------------------
# Popülerlik
# ---------------------------------------------------------------------------
def plot_popularity_by_genre(tracks: pd.DataFrame, ax: plt.Axes) -> None:
    d = tracks[tracks["track_popularity"] > 0]
    order = analysis.popularity_by_genre(tracks).index.tolist()
    sns.boxplot(data=d, x="playlist_genre", y="track_popularity", order=order, ax=ax,
                hue="playlist_genre", palette=GC, legend=False, width=0.55, fliersize=0)
    ax.set_xticks(range(len(order)), [GT[g] for g in order])
    ax.set_xlabel("")
    ax.set_ylabel("Popülerlik (0-100)")
    ax.set_title("Türlere Göre Popülerlik")


def plot_popular_vs_unpopular(tracks: pd.DataFrame, ax: plt.Axes) -> None:
    res = analysis.popular_vs_unpopular(tracks).sort_values("cohens_d")
    colors = [config.SPOTIFY_GREEN if d > 0 else "#ec4647" for d in res["cohens_d"]]
    ax.barh(res["ozellik_tr"], res["cohens_d"], color=colors, height=0.6)
    for x in (-0.2, 0.2):
        ax.axvline(x, color=config.GRID_COLOR, lw=1, ls="--")
    ax.axvline(0, color=config.TEXT_SECONDARY, lw=1)
    ax.set_xlim(-0.5, 0.5)
    ax.grid(axis="x", visible=True)
    ax.set_xlabel("Cohen's d  (popüler üst %25 − az dinlenen alt %25)")
    ax.set_title("Popüler Şarkıları Ne Ayırıyor?")
    ax.text(0.99, 0.02, "|d| < 0,2: ihmal edilebilir", transform=ax.transAxes, ha="right",
            fontsize=8, color=config.TEXT_SECONDARY)


def plot_top_artists(tracks: pd.DataFrame, ax: plt.Axes) -> None:
    top = analysis.top_artists(tracks, n=12, by="popularity").iloc[::-1]
    ax.barh(top.index, top["ort_populerlik"], color=[GC[g] for g in top["ana_tur"]], height=0.65)
    for i, (p, n) in enumerate(zip(top["ort_populerlik"], top["sarki"])):
        ax.text(p + 0.5, i, f"{p:.0f}  ({n} şarkı)", va="center", fontsize=8.5,
                color=config.TEXT_SECONDARY)
    ax.set_xlim(50, top["ort_populerlik"].max() + 10)
    ax.grid(axis="x", visible=True)
    ax.set_xlabel("Ortalama popülerlik (en az 10 şarkısı olanlar)")
    ax.set_title("En Popüler Sanatçılar")


# ---------------------------------------------------------------------------
# Zaman
# ---------------------------------------------------------------------------
def plot_decade_trends(tracks: pd.DataFrame, axes: np.ndarray) -> None:
    yearly = analysis.trends_by_year(tracks, start=1970)
    roll = yearly.rolling(5, center=True, min_periods=2).mean()
    specs = [("loudness", "Ses Yüksekliği (dB): Loudness War", "#ec4647"),
             ("duration_min", "Şarkı Süresi (dk)", "#257de0"),
             ("valence", "Pozitiflik (valence)", "#f2a600"),
             ("acousticness", "Akustiklik", "#00b894")]
    for ax, (col, title, color) in zip(axes.flat, specs):
        ax.scatter(yearly.index, yearly[col], s=10, color=color, alpha=0.35)
        ax.plot(roll.index, roll[col], color=color, lw=2.4)
        ax.set_title(title, fontsize=11)
        ax.set_xlim(1970, 2020)


def plot_genre_share_by_decade(tracks: pd.DataFrame, ax: plt.Axes) -> None:
    share = analysis.genre_share_by_decade(tracks)
    bottom = np.zeros(len(share))
    for g in config.GENRES:
        ax.bar(share.index, share[g], bottom=bottom, color=GC[g], label=GT[g], width=0.7)
        bottom += share[g].values
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(decimals=0))
    ax.set_ylim(0, 100)
    ax.set_title("Veri Setindeki Şarkıların On Yıllara Göre Tür Dağılımı")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=6, frameon=False)


# ---------------------------------------------------------------------------
# Müzikal yapı
# ---------------------------------------------------------------------------
def plot_keys(tracks: pd.DataFrame, ax: plt.Axes) -> None:
    km = analysis.key_mode_distribution(tracks)
    x = np.arange(len(km))
    ax.bar(x, km["Majör"], color=config.SPOTIFY_GREEN, width=0.7, label="Majör")
    ax.bar(x, km["Minör"], bottom=km["Majör"], color=config.SPOTIFY_DARK, width=0.7,
           label="Minör")
    ax.set_xticks(x, km.index, fontsize=9)
    ax.set_ylabel("Şarkı sayısı")
    ax.set_title("Tonlar ve Majör / Minör Dağılımı")
    ax.legend(frameon=False)


def plot_tempo(tracks: pd.DataFrame, ax: plt.Axes) -> None:
    for g in config.GENRES:
        sns.kdeplot(tracks.loc[tracks["playlist_genre"] == g, "tempo"].dropna(), ax=ax,
                    color=GC[g], lw=1.8, label=GT[g], clip=(50, 220))
    ax.axvline(128, color=GC["edm"], ls=":", lw=1.2)
    ax.text(130, ax.get_ylim()[1] * 0.9, "128 BPM\n(EDM standardı)", fontsize=8.5, color=GC["edm"])
    ax.set_xlabel("Tempo (BPM)")
    ax.set_yticks([])
    ax.set_ylabel("")
    ax.set_title("Türlere Göre Tempo Dağılımı")
    ax.legend(frameon=False, fontsize=8.5)


def plot_correlation(tracks: pd.DataFrame, ax: plt.Axes) -> None:
    corr = analysis.feature_correlation_matrix(tracks)
    labels = [config.FEATURE_TR[c].split(" (")[0] for c in corr.columns]
    mask = np.triu(np.ones_like(corr, dtype=bool), k=1)
    sns.heatmap(corr, mask=mask, ax=ax, cmap="RdBu_r", center=0, vmin=-1, vmax=1, annot=True,
                fmt=".2f", annot_kws={"fontsize": 7.5}, linewidths=0.5, linecolor="white",
                xticklabels=labels, yticklabels=labels, cbar_kws={"shrink": 0.7})
    ax.tick_params(axis="x", rotation=40, labelsize=8.5)
    for lbl in ax.get_xticklabels():
        lbl.set_horizontalalignment("right")
    ax.set_title("Özellikler Arası Korelasyon")


# ---------------------------------------------------------------------------
# Model ve kümeler
# ---------------------------------------------------------------------------
def plot_confusion(result: GenreModelResult, ax: plt.Axes) -> None:
    cm = result.confusion.copy()
    cm.index = [GT[g] for g in cm.index]
    cm.columns = [GT[g] for g in cm.columns]
    sns.heatmap(cm, ax=ax, cmap="Greens", annot=True, fmt=".0f", linewidths=0.5,
                linecolor="white", cbar_kws={"label": "Satır yüzdesi"})
    ax.set_xlabel("Tahmin edilen tür")
    ax.set_ylabel("Gerçek tür")
    ax.tick_params(axis="y", rotation=0)
    ax.set_title(f"Tür Tahmini: Karışıklık Matrisi (doğruluk %{result.accuracy * 100:.0f})")


def plot_importance(result: GenreModelResult, ax: plt.Axes) -> None:
    imp = result.importance.iloc[::-1]
    ax.barh(imp["ozellik_tr"], imp["onem"], xerr=imp["std"], color=config.SPOTIFY_GREEN,
            height=0.6, error_kw={"ecolor": "#999", "capsize": 2})
    ax.grid(axis="x", visible=True)
    ax.set_xlabel("Permütasyon önemi (karıştırılınca doğruluk kaybı)")
    ax.set_title("Türü En Çok Ele Veren Özellikler")


def plot_cluster_map(clusters: ClusterResult, ax: plt.Axes) -> None:
    coords = clusters.coords.sample(min(6000, len(clusters.coords)),
                                    random_state=config.RANDOM_SEED)
    palette = ["#1DB954", "#6a4ce2", "#ec4647", "#f2a600", "#257de0", "#ee7fac", "#4fb3d9",
               "#a0785a"]
    for i, name in enumerate(sorted(clusters.names.values())):
        c = coords[coords["cluster"] == name]
        ax.scatter(c["pc1"], c["pc2"], s=5, alpha=0.4, color=palette[i % len(palette)],
                   label=name)
    ev = clusters.explained_variance
    ax.set_xlabel(f"PC1 · enerji ve ses yüksekliği ↔ akustiklik (%{ev[0] * 100:.0f})")
    ax.set_ylabel(f"PC2 · dans ve pozitiflik (%{ev[1] * 100:.0f})")
    ax.grid(axis="x", visible=True)
    ax.set_title(f"Müzik Haritası: {clusters.k} Ses Kümesi (K-Means + PCA)")
    ax.legend(frameon=False, fontsize=8.5, markerscale=3, loc="upper left")


def plot_cluster_genres(clusters: ClusterResult, ax: plt.Axes) -> None:
    mix = clusters.genre_mix
    left = np.zeros(len(mix))
    for g in config.GENRES:
        ax.barh(mix.index, mix[g], left=left, color=GC[g], label=GT[g], height=0.6)
        left += mix[g].values
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter(decimals=0))
    ax.set_title("Ses Kümeleri Hangi Türlerden Oluşuyor?")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=6, frameon=False,
              fontsize=8.5)


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------
def _kpi(ax: plt.Axes, title: str, value: str, sub: str) -> None:
    ax.axis("off")
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, color=config.SPOTIFY_DARK))
    ax.add_patch(plt.Rectangle((0, 0), 0.025, 1, transform=ax.transAxes,
                               color=config.SPOTIFY_GREEN))
    ax.text(0.08, 0.72, title, fontsize=10, color="#b3b3b3", transform=ax.transAxes)
    ax.text(0.08, 0.36, value, fontsize=19, weight="bold", color="white", transform=ax.transAxes)
    ax.text(0.08, 0.12, sub, fontsize=8.5, color="#b3b3b3", transform=ax.transAxes)


def create_dashboard(tracks: pd.DataFrame, result: GenreModelResult,
                     clusters: ClusterResult, path: Path) -> Path:
    ov = analysis.overview(tracks)
    dec = analysis.trends_by_decade(tracks)
    dur_80s = dec.loc["1980'ler", "duration_min"]
    fig = plt.figure(figsize=(18, 14))
    gs = fig.add_gridspec(4, 4, height_ratios=[0.36, 1, 1, 1], hspace=0.5, wspace=0.4,
                          top=0.90, left=0.06, right=0.97)
    fig.suptitle("Spotify – 28 Bin Şarkının Ses Analizi", x=0.06, y=0.965, ha="left",
                 fontsize=22, weight="bold", color=config.TEXT_PRIMARY)
    fig.text(0.06, 0.925, f"{ov['sarki']:,} şarkı · {ov['sanatci']:,} sanatçı · 6 tür, "
             f"{ov['alt_tur']} alt tür · {ov['en_eski_yil']}–{ov['en_yeni_yil']}".replace(",", "."),
             fontsize=11, color=config.TEXT_SECONDARY)
    _kpi(fig.add_subplot(gs[0, 0]), "Medyan şarkı süresi", f"{ov['medyan_sure_dk']:.2f} dk".replace(".", ","),
         f"1980'ler: {dur_80s:.2f} dk".replace(".", ","))
    _kpi(fig.add_subplot(gs[0, 1]), "Ses yüksekliği artışı",
         f"+{dec['loudness'].iloc[-2] - dec['loudness'].iloc[0]:.1f} dB".replace(".", ","),
         f"{dec.index[0]} → {dec.index[-2]}")
    _kpi(fig.add_subplot(gs[0, 2]), "Tür tahmini doğruluğu", f"%{result.accuracy * 100:.0f}",
         f"Rastgele tahmin: %{result.baseline_accuracy * 100:.0f}")
    _kpi(fig.add_subplot(gs[0, 3]), "Ses kümeleri", f"{clusters.k} küme",
         "K-Means, silhouette ile seçildi")

    radar = fig.add_subplot(gs[1, 0:2], projection="polar")
    plot_genre_radar(tracks, radar)
    plot_mood(tracks, fig.add_subplot(gs[1, 2:]))
    trend_axes = np.array([fig.add_subplot(gs[2, i]) for i in range(4)])
    plot_decade_trends(tracks, trend_axes)
    plot_cluster_map(clusters, fig.add_subplot(gs[3, :2]))
    plot_confusion(result, fig.add_subplot(gs[3, 2:]))

    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=100, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def create_all_figures(tracks: pd.DataFrame, result: GenreModelResult,
                       clusters: ClusterResult, out_dir: Path = config.FIGURES_DIR) -> list[Path]:
    _style()
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = [create_dashboard(tracks, result, clusters, out_dir / "00_dashboard.png")]

    def save(name: str, fig: plt.Figure) -> None:
        fig.tight_layout()
        fig.savefig(out_dir / name, dpi=config.FIGURE_DPI, facecolor="white",
                    bbox_inches="tight")
        plt.close(fig)
        paths.append(out_dir / name)

    single = [
        ("02_tur_sapmalari.png", (12, 5), lambda ax: plot_genre_heatmap(tracks, ax)),
        ("04_ruh_hali.png", (11, 5), lambda ax: plot_mood(tracks, ax)),
        ("05_ruh_hali_haritasi.png", (9, 8), lambda ax: plot_valence_energy(tracks, ax)),
        ("06_ture_gore_populerlik.png", (10, 5.5), lambda ax: plot_popularity_by_genre(tracks, ax)),
        ("07_populer_vs_az_dinlenen.png", (10, 6), lambda ax: plot_popular_vs_unpopular(tracks, ax)),
        ("08_populer_sanatcilar.png", (10, 6.5), lambda ax: plot_top_artists(tracks, ax)),
        ("10_on_yillara_gore_turler.png", (11, 5.5),
         lambda ax: plot_genre_share_by_decade(tracks, ax)),
        ("11_tonlar.png", (11, 5), lambda ax: plot_keys(tracks, ax)),
        ("12_tempo.png", (11, 5), lambda ax: plot_tempo(tracks, ax)),
        ("13_korelasyon.png", (10, 8.5), lambda ax: plot_correlation(tracks, ax)),
        ("14_tur_tahmini_karisiklik.png", (8.5, 7), lambda ax: plot_confusion(result, ax)),
        ("15_ozellik_onemi.png", (9, 6), lambda ax: plot_importance(result, ax)),
        ("16_muzik_haritasi.png", (11, 8), lambda ax: plot_cluster_map(clusters, ax)),
        ("17_kume_turleri.png", (11, 5), lambda ax: plot_cluster_genres(clusters, ax)),
    ]
    for name, size, draw in single:
        fig, ax = plt.subplots(figsize=size)
        draw(ax)
        save(name, fig)

    fig = plt.figure(figsize=(9, 8))
    plot_genre_radar(tracks, fig.add_subplot(projection="polar"))
    save("01_tur_radar.png", fig)

    fig, axes = plt.subplots(2, 3, figsize=(14, 7.5))
    plot_feature_distributions(tracks, axes)
    save("03_ozellik_dagilimlari.png", fig)

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    plot_decade_trends(tracks, axes)
    save("09_yillara_gore_trendler.png", fig)

    return sorted(paths)
