"""
Tarayıcıda açılan interaktif dashboard (tek HTML dosyası, Plotly).

İçerik:
    - KPI kartları
    - Müzik haritası (PCA): üzerine gelince şarkı adı ve sanatçı
    - Türlerin ses profili (radar)
    - Yıllara göre trendler (özellik seçilebilir)
    - Popüler vs az dinlenen şarkılar
    - Şarkı öneri demosu: listeden bir şarkı seç, benzer şarkıları gör

Çıktı `docs/index.html` olarak da yazılır; GitHub Pages ile yayınlanabilir.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src import analysis, config
from src.clustering import ClusterResult
from src.model import GenreModelResult
from src.recommender import SongRecommender

LAYOUT = dict(
    template="plotly_white",
    font=dict(family="Inter, Segoe UI, Arial, sans-serif", size=13, color="#191919"),
    margin=dict(l=50, r=20, t=50, b=40),
    hoverlabel=dict(font_size=12),
)
# Plotly.js, Python paketinin beklediği sürümle aynı (jsDelivr CDN)
PLOTLY_CDN = "https://cdn.jsdelivr.net/npm/plotly.js-dist-min@4.1.1/plotly.min.js"
GENRE_COLOR_MAP = {config.GENRE_TR[g]: c for g, c in config.GENRE_COLORS.items()}


def _fig_html(fig: go.Figure, first: bool = False) -> str:
    return fig.to_html(full_html=False, include_plotlyjs=PLOTLY_CDN if first else False,
                       config={"displaylogo": False, "responsive": True})


def music_map(clusters: ClusterResult, n: int = 5000) -> go.Figure:
    d = clusters.coords.sample(min(n, len(clusters.coords)), random_state=config.RANDOM_SEED)
    d = d.assign(Tür=d["playlist_genre"].map(config.GENRE_TR)).sort_values("cluster")
    fig = px.scatter(d, x="pc1", y="pc2", color="cluster", opacity=0.55,
                     hover_name="track_name",
                     hover_data={"track_artist": True, "Tür": True, "track_popularity": True,
                                 "pc1": False, "pc2": False, "cluster": False},
                     labels={"track_artist": "Sanatçı", "track_popularity": "Popülerlik",
                             "cluster": "Ses kümesi", "pc1": "PC1 · enerji ↔ akustiklik",
                             "pc2": "PC2 · dans ve pozitiflik"},
                     color_discrete_sequence=["#1DB954", "#6a4ce2", "#ec4647", "#f2a600",
                                              "#257de0", "#ee7fac", "#4fb3d9", "#a0785a"])
    fig.update_traces(marker=dict(size=5))
    fig.update_layout(**LAYOUT, height=560, legend=dict(orientation="h", y=-0.15),
                      title="Müzik Haritası – noktaların üzerine gel")
    return fig


def genre_radar(tracks: pd.DataFrame) -> go.Figure:
    feats = ["danceability", "energy", "valence", "acousticness", "speechiness",
             "instrumentalness", "liveness"]
    prof = tracks.groupby("playlist_genre")[feats].mean().reindex(config.GENRES)
    labels = [config.FEATURE_TR[f].split(" (")[0] for f in feats]
    fig = go.Figure()
    for g, row in prof.iterrows():
        fig.add_trace(go.Scatterpolar(r=list(row) + [row.iloc[0]], theta=labels + [labels[0]],
                                      name=config.GENRE_TR[g], line=dict(color=config.GENRE_COLORS[g], width=2.5),
                                      fill="toself", opacity=0.55))
    fig.update_layout(**{**LAYOUT, "margin": dict(l=90, r=40, t=60, b=40)}, height=480,
                      title="Türlerin Ses Profili (lejanttan tür aç/kapat)",
                      polar=dict(radialaxis=dict(range=[0, 0.85], showticklabels=False)))
    return fig


def year_trends(tracks: pd.DataFrame) -> go.Figure:
    yearly = analysis.trends_by_year(tracks, start=1970)
    roll = yearly.rolling(5, center=True, min_periods=2).mean()
    feats = ["loudness", "duration_min", "valence", "acousticness", "energy", "speechiness"]
    fig = go.Figure()
    for i, f in enumerate(feats):
        visible = i == 0
        fig.add_trace(go.Scatter(x=yearly.index, y=yearly[f], mode="markers", name="Yıllık",
                                 marker=dict(color="#b3b3b3", size=6), visible=visible))
        fig.add_trace(go.Scatter(x=roll.index, y=roll[f], mode="lines", name="5 yıllık ortalama",
                                 line=dict(color=config.SPOTIFY_GREEN, width=3), visible=visible))
    buttons = []
    for i, f in enumerate(feats):
        vis = [False] * (2 * len(feats))
        vis[2 * i] = vis[2 * i + 1] = True
        buttons.append(dict(label=config.FEATURE_TR[f], method="update",
                            args=[{"visible": vis}, {"yaxis.title.text": config.FEATURE_TR[f]}]))
    fig.update_layout(**LAYOUT, height=460, title="Müzik Yıllar İçinde Nasıl Değişti?",
                      yaxis_title=config.FEATURE_TR[feats[0]],
                      updatemenus=[dict(buttons=buttons, x=1, xanchor="right", y=1.18,
                                        bgcolor="white", bordercolor="#ddd")],
                      legend=dict(orientation="h", y=-0.15))
    return fig


def popularity_effects(tracks: pd.DataFrame) -> go.Figure:
    res = analysis.popular_vs_unpopular(tracks).sort_values("cohens_d")
    fig = go.Figure(go.Bar(
        x=res["cohens_d"], y=res["ozellik_tr"], orientation="h",
        marker_color=[config.SPOTIFY_GREEN if v > 0 else "#ec4647" for v in res["cohens_d"]],
        customdata=res[["populer_ort", "az_dinlenen_ort", "etki"]].round(3),
        hovertemplate="<b>%{y}</b><br>Cohen's d: %{x:.2f}<br>Popüler ort.: %{customdata[0]}"
                      "<br>Az dinlenen ort.: %{customdata[1]}<br>Etki: %{customdata[2]}<extra></extra>"))
    fig.add_vrect(x0=-0.2, x1=0.2, fillcolor="#f0f0f0", line_width=0, layer="below",
                  annotation_text="ihmal edilebilir", annotation_position="top left")
    fig.update_layout(**LAYOUT, height=440, title="Popüler Şarkıları Ne Ayırıyor?",
                      xaxis_title="Cohen's d (popüler üst %25 − az dinlenen alt %25)",
                      xaxis_range=[-0.5, 0.5])
    return fig


def genre_popularity(tracks: pd.DataFrame) -> go.Figure:
    d = tracks[tracks["track_popularity"] > 0].assign(
        Tür=lambda x: x["playlist_genre"].map(config.GENRE_TR))
    order = [config.GENRE_TR[g] for g in analysis.popularity_by_genre(tracks).index]
    fig = px.box(d, x="Tür", y="track_popularity", color="Tür", category_orders={"Tür": order},
                 color_discrete_map=GENRE_COLOR_MAP, points=False,
                 labels={"track_popularity": "Popülerlik"})
    fig.update_layout(**LAYOUT, height=440, showlegend=False, title="Türlere Göre Popülerlik")
    return fig


def recommendation_data(tracks: pd.DataFrame, n_seeds: int = 60, n_recs: int = 8) -> dict:
    """En popüler şarkılar için önerileri önceden hesaplar (statik HTML'de JS ile gösterilir)."""
    rec = SongRecommender.fit(tracks)
    seeds = (tracks.sort_values("track_popularity", ascending=False)
             .drop_duplicates(["track_name", "track_artist"]).head(n_seeds))
    data = {}
    for _, s in seeds.iterrows():
        try:
            r = rec.recommend(s["track_name"], s["track_artist"], n=n_recs, min_popularity=40)
        except KeyError:
            continue
        label = f"{s['track_name']} – {s['track_artist']}"
        data[label] = {
            "genre": config.GENRE_TR[s["playlist_genre"]],
            "recs": [{"t": r_["track_name"], "a": r_["track_artist"],
                      "g": config.GENRE_TR[r_["playlist_genre"]],
                      "p": int(r_["track_popularity"]), "s": float(r_["benzerlik"])}
                     for _, r_ in r.iterrows()],
        }
    return data


PAGE = """<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Spotify Music Analysis – İnteraktif Dashboard</title>
<style>
  :root {{ --green:#1DB954; --dark:#191414; --muted:#6a6a6a; --card:#ffffff; --bg:#f5f6f7; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:Inter,"Segoe UI",Arial,sans-serif; background:var(--bg); color:#191919; }}
  header {{ background:linear-gradient(135deg,#191414 0%,#1d3b2a 100%); color:#fff; padding:42px 6vw 34px; }}
  header h1 {{ margin:0 0 8px; font-size:34px; letter-spacing:-0.5px; }}
  header p {{ margin:0; color:#b3b3b3; font-size:15px; }}
  .kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:14px; margin-top:26px; }}
  .kpi {{ background:rgba(255,255,255,.06); border-left:4px solid var(--green); border-radius:10px; padding:14px 16px; }}
  .kpi .v {{ font-size:26px; font-weight:700; }} .kpi .l {{ color:#b3b3b3; font-size:13px; }} .kpi .s {{ color:#8a8a8a; font-size:12px; margin-top:2px; }}
  main {{ padding:28px 6vw 50px; display:grid; gap:22px; }}
  .card {{ background:var(--card); border-radius:14px; padding:18px 20px; box-shadow:0 1px 3px rgba(0,0,0,.06); }}
  .grid2 {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(min(460px,100%),1fr)); gap:22px; }}
  .grid2 > * {{ min-width:0; overflow:hidden; }}
  .card .plotly-graph-div {{ width:100% !important; }}
  .card h2 {{ margin:4px 0 4px; font-size:19px; }} .card p.note {{ margin:0 0 6px; color:var(--muted); font-size:14px; }}
  select {{ font-size:15px; padding:9px 12px; border-radius:8px; border:1px solid #ccc; width:100%; max-width:560px; }}
  table {{ width:100%; border-collapse:collapse; margin-top:14px; font-size:14px; }}
  th,td {{ text-align:left; padding:9px 8px; border-bottom:1px solid #eee; }} th {{ color:var(--muted); font-weight:600; }}
  .bar {{ height:8px; background:#e9e9e9; border-radius:4px; overflow:hidden; min-width:90px; }}
  .bar > span {{ display:block; height:100%; background:var(--green); }}
  .pill {{ display:inline-block; padding:2px 9px; border-radius:99px; font-size:12px; color:#fff; }}
  footer {{ text-align:center; color:var(--muted); font-size:13px; padding:0 0 30px; }}
  a {{ color:#128c41; }}
</style>
</head>
<body>
<header>
  <h1>🎧 Spotify Music Analysis</h1>
  <p>{subtitle}</p>
  <div class="kpis">{kpis}</div>
</header>
<main>
  <section class="card">
    <h2>🔎 Şarkı Öneri Motoru</h2>
    <p class="note">Bir şarkı seç; ses özellikleri (dans, enerji, pozitiflik, akustiklik, tempo…) en çok benzeyen şarkılar kosinüs benzerliğiyle bulunur. Dinleme geçmişi kullanılmaz.</p>
    <select id="seed"></select>
    <table id="recs"><thead><tr><th>#</th><th>Şarkı</th><th>Sanatçı</th><th>Tür</th><th>Popülerlik</th><th>Benzerlik</th></tr></thead><tbody></tbody></table>
  </section>
  <section class="card"><p class="note">Her nokta bir şarkı. Türler insanların koyduğu etiketler; kümeler ise sadece sese bakılarak bulundu.</p>{map}</section>
  <div class="grid2">
    <section class="card">{radar}</section>
    <section class="card">{trends}</section>
  </div>
  <div class="grid2">
    <section class="card">{effects}</section>
    <section class="card">{genrepop}</section>
  </div>
</main>
<footer>Veri: TidyTuesday 2020-01-21 (spotifyr ile Spotify Web API'den toplanmış) · <a href="https://github.com/FerhatAkyuz/spotify-music-analysis">Kaynak kod</a> · Ferhat Akyüz</footer>
<script>
const DATA = {recs_json};
const COLORS = {colors_json};
const sel = document.getElementById("seed");
Object.keys(DATA).forEach(k => {{ const o = document.createElement("option"); o.value = k; o.textContent = k; sel.appendChild(o); }});
function esc(s) {{ const d = document.createElement("div"); d.textContent = s; return d.innerHTML; }}
function render() {{
  const rows = DATA[sel.value].recs.map((r, i) => `<tr><td>${{i + 1}}</td><td><b>${{esc(r.t)}}</b></td><td>${{esc(r.a)}}</td>
    <td><span class="pill" style="background:${{COLORS[r.g] || '#999'}}">${{r.g}}</span></td>
    <td>${{r.p}}</td><td><div class="bar"><span style="width:${{Math.max(0, (r.s - 0.8) / 0.2 * 100)}}%"></span></div>
    <small>${{r.s.toFixed(3)}}</small></td></tr>`).join("");
  document.querySelector("#recs tbody").innerHTML = rows;
}}
sel.addEventListener("change", render); render();
// Grafikleri kart genişliğine sığdır (ilk çizimde ızgara düzeni henüz oturmamış olabilir)
function fitPlots() {{ document.querySelectorAll(".plotly-graph-div").forEach(d => Plotly.Plots.resize(d)); }}
window.addEventListener("load", fitPlots); window.addEventListener("resize", fitPlots);
</script>
</body>
</html>
"""


def build_dashboard(tracks: pd.DataFrame, result: GenreModelResult, clusters: ClusterResult,
                    out_paths: list[Path] | None = None) -> list[Path]:
    out_paths = out_paths or [config.REPORTS_DIR / "interactive_dashboard.html",
                              config.ROOT_DIR / "docs" / "index.html"]
    ov = analysis.overview(tracks)
    dec = analysis.trends_by_decade(tracks)
    dur_80s = dec.loc["1980'ler", "duration_min"]

    def kpi(label: str, value: str, sub: str) -> str:
        return (f'<div class="kpi"><div class="l">{html.escape(label)}</div>'
                f'<div class="v">{html.escape(value)}</div><div class="s">{html.escape(sub)}</div></div>')

    kpis = "".join([
        kpi("Şarkı", f"{ov['sarki']:,}".replace(",", "."), f"{ov['sanatci']:,} sanatçı".replace(",", ".")),
        kpi("Medyan süre", f"{ov['medyan_sure_dk']:.2f} dk".replace(".", ","),
            f"1980'ler: {dur_80s:.2f} dk".replace(".", ",")),
        kpi("Loudness war", f"+{dec['loudness'].iloc[-2] - dec['loudness'].iloc[0]:.1f} dB".replace(".", ","),
            f"{dec.index[0]} → {dec.index[-2]}"),
        kpi("Tür tahmini", f"%{result.accuracy * 100:.0f}", f"rastgele: %{result.baseline_accuracy * 100:.0f}"),
        kpi("Ses kümesi", str(clusters.k), "K-Means + PCA"),
    ])
    page = PAGE.format(
        subtitle=html.escape(f"{ov['sarki']:,}".replace(",", ".") + " şarkının ses özellikleri, "
                             f"popülerliği ve {ov['en_eski_yil']}–{ov['en_yeni_yil']} arası değişimi"),
        kpis=kpis,
        map=_fig_html(music_map(clusters), first=True),
        radar=_fig_html(genre_radar(tracks)),
        trends=_fig_html(year_trends(tracks)),
        effects=_fig_html(popularity_effects(tracks)),
        genrepop=_fig_html(genre_popularity(tracks)),
        recs_json=json.dumps(recommendation_data(tracks), ensure_ascii=False).replace("</", "<\\/"),
        colors_json=json.dumps(GENRE_COLOR_MAP, ensure_ascii=False),
    )
    for p in out_paths:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(page, encoding="utf-8")
    return out_paths
