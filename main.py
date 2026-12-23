"""
Spotify Music Analysis - komut satırı arayüzü.

Komutlar:
    python main.py analyze                      # tüm analiz: grafikler, rapor, interaktif dashboard
    python main.py analyze --no-figures         # grafikler hariç (hızlı)
    python main.py recommend "Blinding Lights"  # benzer şarkılar
    python main.py recommend "bad guy" --artist "Billie Eilish" -n 15 --same-genre
    python main.py mood --energy 0.9 --valence 0.9 --danceability 0.8
    python main.py compare "Blinding Lights" "Bohemian Rhapsody"
"""
from __future__ import annotations

import argparse
import sys
import time

import pandas as pd

from src import analysis, config
from src.cleaning import clean, to_tracks
from src.data_loader import data_quality_report, load_raw


def load_tracks() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    raw = load_raw()
    rows = clean(raw)
    return to_tracks(rows), rows, data_quality_report(raw)


def print_table(df: pd.DataFrame) -> None:
    with pd.option_context("display.max_colwidth", 38, "display.width", 140):
        print(df.to_string())


# ---------------------------------------------------------------------------
# Komutlar
# ---------------------------------------------------------------------------
def cmd_analyze(args: argparse.Namespace) -> int:
    from src.clustering import cluster_tracks
    from src.interactive import build_dashboard
    from src.model import train_genre_model
    from src.report import write_report

    start = time.perf_counter()
    print("📥 [1/6] Veri yükleniyor ve doğrulanıyor...")
    tracks, rows, quality = load_tracks()
    print(f"   {quality['satir']:,} satır → {len(tracks):,} benzersiz şarkı")

    print("🧹 [2/6] Temizlenmiş veri kaydediliyor...")
    config.PROCESSED_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    tracks.to_csv(config.PROCESSED_DATA_PATH, index=False, encoding="utf-8")

    print("🤖 [3/6] Tür tahmin modeli eğitiliyor...")
    result = train_genre_model(tracks)
    print(f"   Doğruluk %{result.accuracy * 100:.1f} (taban %{result.baseline_accuracy * 100:.1f})")

    print("🗺️  [4/6] Ses kümeleri bulunuyor...")
    clusters = cluster_tracks(tracks)
    print(f"   {clusters.k} küme: {', '.join(n.split('. ', 1)[1] for n in clusters.names.values())}")

    if not args.no_figures:
        from src.visualization import create_all_figures
        print("📊 [5/6] Grafikler ve interaktif dashboard oluşturuluyor...")
        paths = create_all_figures(tracks, result, clusters)
        build_dashboard(tracks, result, clusters)
        print(f"   {len(paths)} grafik + reports/interactive_dashboard.html + docs/index.html")
    else:
        print("⏭️  [5/6] Grafikler atlandı")

    print("📝 [6/6] Rapor yazılıyor...")
    write_report(tracks, rows, quality, result, clusters)
    print("   reports/analysis_report.md + reports/tables/*.csv")

    ov = analysis.overview(tracks, rows)
    dec = analysis.trends_by_decade(tracks)
    print("\n" + "=" * 60)
    print(" 🎧 SPOTIFY – ÖZET")
    print("=" * 60)
    print(f" Şarkı / sanatçı      : {ov['sarki']:,} / {ov['sanatci']:,}")
    print(f" En popüler tür       : {analysis.popularity_by_genre(tracks).index[0]}")
    print(f" Loudness war         : {dec['loudness'].iloc[0]:.1f} dB ({dec.index[0]}) → "
          f"{dec['loudness'].iloc[-2]:.1f} dB ({dec.index[-2]})")
    print(f" Tür tahmini          : %{result.accuracy * 100:.1f} doğruluk")
    print(f" Ses kümesi           : {clusters.k}")
    print("=" * 60)
    print(f"✅ Tamamlandı ({time.perf_counter() - start:.1f} sn)\n")
    return 0


def cmd_recommend(args: argparse.Namespace) -> int:
    from src.recommender import SongNotFoundError, SongRecommender

    tracks, _, _ = load_tracks()
    rec = SongRecommender.fit(tracks)
    try:
        seed = rec.tracks.iloc[rec.find(args.title, args.artist)]
    except SongNotFoundError as exc:
        print(f"❌ {exc.args[0]}", file=sys.stderr)
        return 1
    print(f"\n🎵 {seed['track_name']} – {seed['track_artist']} "
          f"({config.GENRE_TR[seed['playlist_genre']]}, {seed['release_year']})\n")
    print_table(rec.recommend(args.title, args.artist, n=args.n, same_genre=args.same_genre,
                              min_popularity=args.min_popularity))
    return 0


def cmd_mood(args: argparse.Namespace) -> int:
    from src.recommender import SongRecommender

    targets = {k: v for k, v in vars(args).items()
               if k in ("energy", "valence", "danceability", "acousticness", "tempo")
               and v is not None}
    if not targets:
        print("En az bir hedef özellik verin (ör. --energy 0.8).", file=sys.stderr)
        return 2
    tracks, _, _ = load_tracks()
    rec = SongRecommender.fit(tracks)
    print("\n🎯 Hedef: " + ", ".join(f"{config.FEATURE_TR[k]} = {v}" for k, v in targets.items())
          + "\n")
    print_table(rec.recommend_from_features(n=args.n, min_popularity=args.min_popularity,
                                            **targets))
    return 0


def cmd_compare(args: argparse.Namespace) -> int:
    from src.recommender import SongNotFoundError, SongRecommender

    tracks, _, _ = load_tracks()
    rec = SongRecommender.fit(tracks)
    try:
        print_table(rec.explain(args.first, args.second))
    except SongNotFoundError as exc:
        print(f"❌ {exc.args[0]}", file=sys.stderr)
        return 1
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="spotify-analysis",
                                     description="🎧 Spotify şarkı analizi ve öneri motoru")
    sub = parser.add_subparsers(dest="command", required=True, metavar="KOMUT")

    p = sub.add_parser("analyze", help="Tüm analizi çalıştır")
    p.add_argument("--no-figures", action="store_true", help="Grafikleri üretme")
    p.set_defaults(func=cmd_analyze)

    p = sub.add_parser("recommend", help="Bir şarkıya benzeyen şarkıları öner")
    p.add_argument("title", help="Şarkı adı (tam veya kısmi)")
    p.add_argument("--artist", help="Sanatçı (aynı adlı şarkıları ayırmak için)")
    p.add_argument("-n", type=int, default=10, help="Öneri sayısı (varsayılan 10)")
    p.add_argument("--same-genre", action="store_true", help="Sadece aynı türden öner")
    p.add_argument("--min-popularity", type=int, default=30)
    p.set_defaults(func=cmd_recommend)

    p = sub.add_parser("mood", help="Hedef ruh haline göre şarkı öner")
    for f in ("energy", "valence", "danceability", "acousticness"):
        p.add_argument(f"--{f}", type=float, help=f"{config.FEATURE_TR[f]} (0-1)")
    p.add_argument("--tempo", type=float, help="Tempo (BPM)")
    p.add_argument("-n", type=int, default=10)
    p.add_argument("--min-popularity", type=int, default=50)
    p.set_defaults(func=cmd_mood)

    p = sub.add_parser("compare", help="İki şarkının ses özelliklerini karşılaştır")
    p.add_argument("first")
    p.add_argument("second")
    p.set_defaults(func=cmd_compare)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
