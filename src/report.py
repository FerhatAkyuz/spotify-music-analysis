"""
Analiz tablolarını CSV'ye aktarır ve bulguları içeren Markdown raporu yazar.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src import analysis, config
from src.clustering import ClusterResult
from src.model import GenreModelResult
from src.recommender import SongRecommender


def _fmt(v) -> str:
    if isinstance(v, (bool, )):
        return "✔" if v else ""
    if isinstance(v, float):
        if pd.isna(v):
            return ""
        if v != 0 and abs(v) < 0.001:
            return f"{v:.1e}"
        if v.is_integer() and abs(v) >= 1:
            return f"{v:,.0f}"
        return f"{v:,.3f}".rstrip("0").rstrip(".")
    return str(v)


def _md(df: pd.DataFrame, index: bool = True) -> str:
    data = df.reset_index() if index else df.copy()
    data = data.rename(columns={"index": "#"})
    lines = ["| " + " | ".join(map(str, data.columns)) + " |",
             "| " + " | ".join("---" for _ in data.columns) + " |"]
    for row in data.itertuples(index=False):
        lines.append("| " + " | ".join(_fmt(v) for v in row) + " |")
    return "\n".join(lines)


def build_tables(tracks: pd.DataFrame, result: GenreModelResult,
                 clusters: ClusterResult) -> dict[str, pd.DataFrame]:
    return {
        "tur_profilleri": analysis.genre_profiles(tracks),
        "tur_z_skorlari": analysis.genre_feature_zscores(tracks),
        "alt_turler": analysis.subgenre_summary(tracks),
        "coklu_tur_kombinasyonlari": analysis.genre_overlap(tracks),
        "populerlik_korelasyonlari": analysis.popularity_correlations(tracks),
        "populer_vs_az_dinlenen": analysis.popular_vs_unpopular(tracks),
        "ture_gore_populerlik": analysis.popularity_by_genre(tracks),
        "en_cok_sarkisi_olan_sanatcilar": analysis.top_artists(tracks, n=25),
        "en_populer_sanatcilar": analysis.top_artists(tracks, n=25, by="popularity"),
        "on_yillara_gore_trendler": analysis.trends_by_decade(tracks),
        "yillara_gore_trendler": analysis.trends_by_year(tracks),
        "on_yillara_gore_turler": analysis.genre_share_by_decade(tracks),
        "ton_dagilimi": analysis.key_mode_distribution(tracks),
        "ture_gore_major_minor": analysis.mode_by_genre(tracks),
        "ture_gore_tempo": analysis.tempo_summary(tracks),
        "ruh_hali": analysis.mood_distribution(tracks),
        "korelasyon_matrisi": analysis.feature_correlation_matrix(tracks),
        "model_sinif_raporu": result.report,
        "model_karisiklik_matrisi": result.confusion,
        "model_ozellik_onemi": result.importance,
        "kume_profilleri": clusters.profiles,
        "kume_tur_dagilimi": clusters.genre_mix,
        "kume_silhouette": clusters.silhouette_by_k.to_frame(),
        "pca_yukleri": clusters.loadings,
    }


def export_tables(tables: dict[str, pd.DataFrame], out_dir: Path = config.TABLES_DIR) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(out_dir / f"{name}.csv", encoding="utf-8")


def build_report(tracks: pd.DataFrame, rows: pd.DataFrame, quality: dict,
                 tables: dict[str, pd.DataFrame], result: GenreModelResult,
                 clusters: ClusterResult) -> str:
    ov = analysis.overview(tracks, rows)
    dec = tables["on_yillara_gore_trendler"]
    dur_80s = dec.loc["1980'ler", "duration_min"]
    val_00s, val_10s = dec.loc["2000'ler", "valence"], dec.loc["2010'ler", "valence"]
    rec = SongRecommender.fit(tracks)
    examples = []
    for title, artist in [("Blinding Lights", "The Weeknd"), ("bad guy", "Billie Eilish"),
                          ("Circles", "Post Malone")]:
        try:
            r = rec.recommend(title, artist, n=5, min_popularity=40)
            examples += [f"**{title} – {artist}** için öneriler:", "",
                         _md(r[["track_name", "track_artist", "playlist_genre", "benzerlik"]]), ""]
        except KeyError:
            continue

    lines = [
        "# 🎧 Spotify Şarkı Analizi – Rapor",
        "",
        "> Bu rapor `python main.py analyze` komutuyla otomatik üretilmiştir.",
        "",
        "## 1. Veri ve Temizleme",
        "",
        "| Adım | Sonuç |",
        "| --- | --- |",
        f"| Ham satır (şarkı × çalma listesi) | {quality['satir']:,} |",
        f"| Benzersiz şarkı | {quality['benzersiz_sarki']:,} |",
        f"| Birden fazla listede tekrar eden satır | {quality['tekrar_eden_satir']:,} |",
        f"| Adı/sanatçısı eksik (çıkarıldı) | {quality['eksik_isim_sanatci']} |",
        f"| Popülerliği 0 (popülerlik analizlerinde hariç) | {quality['populerlik_sifir']:,} |",
        f"| Tempo = 0 (ölçüm hatası, boş bırakıldı) | {quality['tempo_sifir']} |",
        f"| Sadece yıl bilgisi olan yayın tarihi | {quality['sadece_yil_tarihli']:,} |",
        "",
        "Bir şarkı birden fazla çalma listesinde (ve türde) bulunabildiği için analizler "
        "şarkı düzeyinde tekilleştirilmiş tabloyla yapıldı. Şarkının türü olarak ilk "
        f"göründüğü listenin türü alındı; {ov['coklu_turde_sarki']:,} şarkı birden fazla türde yer alıyor.",
        "",
        "## 2. Genel Bakış",
        "",
        "| Metrik | Değer |",
        "| --- | --- |",
        f"| Şarkı / sanatçı / albüm | {ov['sarki']:,} / {ov['sanatci']:,} / {ov['album']:,} |",
        f"| Çalma listesi | {ov['calma_listesi']} |",
        f"| Tür / alt tür | {ov['tur']} / {ov['alt_tur']} |",
        f"| Yayın yılı aralığı | {ov['en_eski_yil']} – {ov['en_yeni_yil']} |",
        f"| Son 5 yılda (2015+) çıkan şarkı oranı | %{ov['son_5_yil_orani']} |",
        f"| Medyan süre / tempo | {ov['medyan_sure_dk']} dk / {ov['medyan_tempo']} BPM |",
        f"| Majör tonda şarkı oranı | %{ov['majör_oran']} |",
        "",
        "## 3. Türler",
        "",
        _md(tables["tur_profilleri"]),
        "",
        "### Ortalamadan sapma (standart sapma cinsinden)",
        "",
        _md(tables["tur_z_skorlari"]),
        "",
        "- **EDM:** en enerjik, en yüksek sesli, en enstrümantal ve en az pozitif tür.",
        "- **Rap:** konuşma oranı belirgin şekilde yüksek, en dans edilebilir türlerden.",
        "- **Rock:** en az dans edilebilir, en uzun şarkılar.",
        "- **Latin:** en pozitif (mutlu) tür.",
        "- **R&B:** en sakin ve en akustik tür.",
        "",
        "### En popüler alt türler",
        "",
        _md(tables["alt_turler"].head(10)),
        "",
        "### Ruh hali (pozitiflik × enerji)",
        "",
        _md(tables["ruh_hali"]),
        "",
        "## 4. Popülerlik",
        "",
        _md(tables["ture_gore_populerlik"]),
        "",
        "### Popüler (üst %25) ve az dinlenen (alt %25) şarkılar",
        "",
        _md(tables["populer_vs_az_dinlenen"]),
        "",
        "Hiçbir ses özelliğinin popülerlikle **orta veya büyük** düzeyde ilişkisi yok: "
        f"en büyük etki bile küçük (|d| = {tables['populer_vs_az_dinlenen']['cohens_d'].abs().max():.2f}, "
        f"en güçlü korelasyon |r| = {tables['populerlik_korelasyonlari']['pearson_r'].abs().max():.2f}). "
        "Popüler şarkılar biraz daha kısa ve daha az enstrümantal; ama popülerliği asıl "
        "belirleyen şeyler (sanatçının tanınırlığı, pazarlama, çalma listesi yerleşimi) bu veride yok.",
        "",
        "### En popüler sanatçılar (en az 10 şarkı)",
        "",
        _md(tables["en_populer_sanatcilar"].head(10)),
        "",
        "## 5. Müzik Zamanla Nasıl Değişti?",
        "",
        _md(dec),
        "",
        f"- **Loudness war:** Ortalama ses yüksekliği {dec.index[0]}'den {dec.index[-2]}'e "
        f"{dec['loudness'].iloc[0]:.1f} dB → {dec['loudness'].iloc[-2]:.1f} dB "
        f"(+{dec['loudness'].iloc[-2] - dec['loudness'].iloc[0]:.1f} dB).",
        f"- **Şarkılar kısalıyor:** 1980'lerde ortalama {dur_80s:.2f} dk, "
        f"2020'lerde {dec['duration_min'].iloc[-1]:.2f} dk.",
        f"- **Müzik hüzünleniyor:** Pozitiflik 2000'lerde {val_00s:.2f} iken "
        f"2010'larda {val_10s:.2f}.",
        "",
        "Not: Veri seti 2020'deki çalma listelerinden toplandığı için eski şarkılar o "
        "dönemin tamamını değil, bugün hâlâ dinlenen \"klasikleri\" temsil eder.",
        "",
        "## 6. Müzikal Yapı",
        "",
        _md(tables["ton_dagilimi"]),
        "",
        _md(tables["ture_gore_major_minor"]),
        "",
        _md(tables["ture_gore_tempo"]),
        "",
        "## 7. Ses Özelliklerinden Tür Tahmini",
        "",
        f"Random Forest (200 ağaç), sadece tek bir türde yer alan şarkılar, %80 eğitim / %20 test "
        f"({result.n_train:,} / {result.n_test:,}).",
        "",
        "| Model | Doğruluk |",
        "| --- | --- |",
        f"| Taban (en sık sınıf) | %{result.baseline_accuracy * 100:.1f} |",
        f"| Random Forest | **%{result.accuracy * 100:.1f}** (makro F1 {result.macro_f1:.3f}) |",
        "",
        _md(result.report),
        "",
        "### Karışıklık matrisi (satır yüzdesi)",
        "",
        _md(result.confusion),
        "",
        "Rock, EDM ve Rap sesleriyle kolay ayırt ediliyor. **Pop** ise en zor tür: "
        "pop şarkıların sadece üçte biri doğru tahmin ediliyor, çünkü pop ses olarak her "
        "türden bir şey barındırıyor. Latin ve R&B sıkça Rap ile karışıyor (reggaeton ve "
        "urban contemporary alt türleri).",
        "",
        _md(result.importance),
        "",
        "## 8. Müzik Haritası: Ses Kümeleri",
        "",
        f"K-Means, k = {clusters.k} (silhouette skoruna göre seçildi). "
        f"PCA ilk iki bileşeni varyansın %{sum(clusters.explained_variance) * 100:.0f}'ini açıklıyor.",
        "",
        _md(clusters.silhouette_by_k.to_frame()),
        "",
        _md(clusters.profiles),
        "",
        _md(clusters.genre_mix),
        "",
        "## 9. Şarkı Öneri Motoru",
        "",
        "Standartlaştırılmış ve ağırlıklandırılmış ses özellikleri üzerinden kosinüs benzerliği. "
        "Aynı şarkının remix / farklı sürümleri sonuçlardan çıkarılır.",
        "",
        *examples,
    ]
    return "\n".join(lines)


def write_report(tracks: pd.DataFrame, rows: pd.DataFrame, quality: dict,
                 result: GenreModelResult, clusters: ClusterResult,
                 path: Path = config.REPORT_PATH) -> Path:
    tables = build_tables(tracks, result, clusters)
    export_tables(tables)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(build_report(tracks, rows, quality, tables, result, clusters),
                    encoding="utf-8")
    return path
