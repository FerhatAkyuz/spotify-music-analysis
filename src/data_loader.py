"""
Ham veriyi okuma ve doğrulama.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src import config


class DataValidationError(ValueError):
    """Veri beklenen şemaya veya değer aralıklarına uymadığında fırlatılır."""


def load_raw(path: str | Path = config.RAW_DATA_PATH) -> pd.DataFrame:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(
            f"Veri dosyası bulunamadı: {path}\n"
            "TidyTuesday 2020-01-21 'spotify_songs.csv' dosyasını data/raw/ altına koyun.")
    df = pd.read_csv(path)
    validate(df)
    return df


def validate(df: pd.DataFrame) -> None:
    """Zorunlu sütunlar ve değer aralıkları."""
    missing = [c for c in config.EXPECTED_COLUMNS if c not in df.columns]
    if missing:
        raise DataValidationError(f"Eksik sütun(lar): {missing}")
    for col in config.AUDIO_FEATURES_01:
        if not df[col].between(0, 1).all():
            raise DataValidationError(f"'{col}' 0-1 aralığı dışında değer içeriyor.")
    if not df["track_popularity"].between(0, 100).all():
        raise DataValidationError("track_popularity 0-100 aralığı dışında.")
    if not df["key"].between(-1, 11).all() or not df["mode"].isin([0, 1]).all():
        raise DataValidationError("key/mode geçersiz değer içeriyor.")
    if (df["duration_ms"] <= 0).any() or (df["tempo"] < 0).any():
        raise DataValidationError("duration_ms/tempo negatif veya sıfır olamaz.")


def data_quality_report(df: pd.DataFrame) -> dict:
    return {
        "satir": int(len(df)),
        "benzersiz_sarki": int(df["track_id"].nunique()),
        "tekrar_eden_satir": int(df["track_id"].duplicated().sum()),
        "eksik_isim_sanatci": int(df[["track_name", "track_artist"]].isna().any(axis=1).sum()),
        "populerlik_sifir": int((df["track_popularity"] == 0).sum()),
        "tempo_sifir": int((df["tempo"] == 0).sum()),
        "sadece_yil_tarihli": int((df["track_album_release_date"].str.len() == 4).sum()),
    }
