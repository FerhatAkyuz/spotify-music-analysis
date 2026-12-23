"""
Ses özelliklerinden tür tahmini (sınıflandırma).

Soru: Bir şarkının sadece ses özelliklerine (dans edilebilirlik, enerji,
tempo, ...) bakarak hangi türe ait olduğunu tahmin edebilir miyiz?

Basit bir taban model (en sık sınıf) ile Random Forest karşılaştırılır;
hangi türlerin karıştığı ve hangi özelliklerin belirleyici olduğu raporlanır.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split

from src import config

FEATURES = config.AUDIO_FEATURES + ["key", "mode"]


@dataclass
class GenreModelResult:
    baseline_accuracy: float
    accuracy: float
    macro_f1: float
    report: pd.DataFrame
    confusion: pd.DataFrame
    importance: pd.DataFrame
    n_train: int
    n_test: int


def prepare_xy(tracks: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """Sadece tek bir türde yer alan şarkıları kullanır (etiket belirsizliğini önlemek için)."""
    d = tracks[(tracks["n_genres"] == 1)].dropna(subset=FEATURES)
    return d[FEATURES], d["playlist_genre"]


def train_genre_model(tracks: pd.DataFrame, seed: int = config.RANDOM_SEED,
                      n_estimators: int = 200) -> GenreModelResult:
    X, y = prepare_xy(tracks)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=seed, stratify=y)

    baseline = DummyClassifier(strategy="most_frequent").fit(X_train, y_train)
    model = RandomForestClassifier(n_estimators=n_estimators, min_samples_leaf=2,
                                   n_jobs=-1, random_state=seed).fit(X_train, y_train)
    pred = model.predict(X_test)

    labels = config.GENRES
    report = pd.DataFrame(classification_report(y_test, pred, labels=labels,
                                                output_dict=True, zero_division=0)).T
    report = report.loc[labels, ["precision", "recall", "f1-score", "support"]]
    report.columns = ["kesinlik", "duyarlilik", "f1", "ornek"]

    cm = confusion_matrix(y_test, pred, labels=labels, normalize="true") * 100
    confusion = pd.DataFrame(cm, index=labels, columns=labels).round(1)
    confusion.index.name = "gercek"
    confusion.columns.name = "tahmin"

    rng = np.random.default_rng(seed)
    sample = rng.choice(len(X_test), size=min(2000, len(X_test)), replace=False)
    perm = permutation_importance(model, X_test.iloc[sample], y_test.iloc[sample],
                                  n_repeats=5, random_state=seed, n_jobs=-1)
    importance = pd.DataFrame({
        "ozellik": FEATURES,
        "ozellik_tr": [config.FEATURE_TR.get(f, f) for f in FEATURES],
        "onem": perm.importances_mean,
        "std": perm.importances_std,
    }).sort_values("onem", ascending=False).set_index("ozellik")

    return GenreModelResult(
        baseline_accuracy=round(accuracy_score(y_test, baseline.predict(X_test)), 4),
        accuracy=round(accuracy_score(y_test, pred), 4),
        macro_f1=round(f1_score(y_test, pred, average="macro"), 4),
        report=report.round(3),
        confusion=confusion,
        importance=importance.round(4),
        n_train=len(X_train),
        n_test=len(X_test),
    )
