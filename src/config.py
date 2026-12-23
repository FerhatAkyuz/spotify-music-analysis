"""
Proje genelinde kullanılan sabitler ve ayarlar.
"""
from pathlib import Path

# ---------------------------------------------------------------------------
# Dosya yolları
# ---------------------------------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parents[1]
RAW_DATA_PATH = ROOT_DIR / "data" / "raw" / "spotify_songs.csv"
PROCESSED_DATA_PATH = ROOT_DIR / "data" / "processed" / "tracks_clean.csv"
REPORTS_DIR = ROOT_DIR / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
TABLES_DIR = REPORTS_DIR / "tables"
REPORT_PATH = REPORTS_DIR / "analysis_report.md"

# ---------------------------------------------------------------------------
# Veri şeması
# ---------------------------------------------------------------------------
ID_COLUMNS = ["track_id", "track_name", "track_artist", "track_album_id",
              "track_album_name", "track_album_release_date"]
PLAYLIST_COLUMNS = ["playlist_name", "playlist_id", "playlist_genre", "playlist_subgenre"]

# 0-1 aralığındaki ses özellikleri (Spotify Audio Features)
AUDIO_FEATURES_01 = ["danceability", "energy", "speechiness", "acousticness",
                     "instrumentalness", "liveness", "valence"]
AUDIO_FEATURES = AUDIO_FEATURES_01 + ["loudness", "tempo", "duration_min"]
EXPECTED_COLUMNS = (ID_COLUMNS + ["track_popularity"] + PLAYLIST_COLUMNS
                    + AUDIO_FEATURES_01 + ["key", "loudness", "mode", "tempo", "duration_ms"])

# Özellik adlarının Türkçe karşılıkları
FEATURE_TR = {
    "danceability": "Dans edilebilirlik",
    "energy": "Enerji",
    "speechiness": "Konuşma oranı",
    "acousticness": "Akustiklik",
    "instrumentalness": "Enstrümantallik",
    "liveness": "Canlı kayıt",
    "valence": "Pozitiflik (valence)",
    "loudness": "Ses yüksekliği (dB)",
    "tempo": "Tempo (BPM)",
    "duration_min": "Süre (dk)",
    "track_popularity": "Popülerlik",
    "key": "Ton",
    "mode": "Majör/Minör",
}

GENRES = ["pop", "rap", "rock", "latin", "r&b", "edm"]
GENRE_TR = {"pop": "Pop", "rap": "Rap", "rock": "Rock", "latin": "Latin",
            "r&b": "R&B", "edm": "EDM"}

KEY_NAMES = ["C", "C♯/D♭", "D", "D♯/E♭", "E", "F", "F♯/G♭", "G", "G♯/A♭", "A",
             "A♯/B♭", "B"]
MODE_NAMES = {0: "Minör", 1: "Majör"}

# Popülerlik grupları (yüzdelik dilimlere göre)
POPULAR_QUANTILE = 0.75      # üst %25 -> "Popüler"
UNPOPULAR_QUANTILE = 0.25    # alt %25 -> "Az dinlenen"

# Ruh hali (valence x energy) eşiği
MOOD_THRESHOLD = 0.5

RANDOM_SEED = 42

# ---------------------------------------------------------------------------
# Grafik ayarları
# ---------------------------------------------------------------------------
SPOTIFY_GREEN = "#1DB954"
SPOTIFY_DARK = "#191414"
GENRE_COLORS = {"pop": "#ee7fac", "rap": "#f2a600", "rock": "#ec4647",
                "latin": "#00b894", "r&b": "#6a4ce2", "edm": "#257de0"}
TEXT_PRIMARY = "#191919"
TEXT_SECONDARY = "#666666"
GRID_COLOR = "#e6e6e6"
FIGURE_DPI = 150
