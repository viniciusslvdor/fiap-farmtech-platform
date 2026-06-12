from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

from models.entities import YieldPrediction


class PredictionService:
    def __init__(self) -> None:
        self._model = LinearRegression()
        self._trained = False
        self._r2 = 0.0

    def fit(self, df: pd.DataFrame) -> None:
        features = df[["precipitation", "specific_humidity", "relative_humidity", "temperature"]]
        target = df["yield"]

        x_train, x_test, y_train, y_test = train_test_split(features, target, test_size=0.2, random_state=42)
        self._model.fit(x_train, y_train)
        self._r2 = float(self._model.score(x_test, y_test))
        self._trained = True

    def predict(self, precipitation: float, specific_humidity: float, relative_humidity: float, temperature: float) -> YieldPrediction:
        if not self._trained:
            raise RuntimeError("Prediction model has not been trained yet.")

        arr = np.array([[precipitation, specific_humidity, relative_humidity, temperature]], dtype=float)
        pred = float(self._model.predict(arr)[0])

        if pred < 7000:
            risk_level = "HIGH"
        elif pred < 10000:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"

        confidence = max(0.0, min(1.0, self._r2))

        return YieldPrediction(
            predicted_yield=round(pred, 2),
            confidence_score=round(confidence, 3),
            risk_level=risk_level,
            model_name="LinearRegression-v1",
        )
