from __future__ import annotations

import pandas as pd

from models.entities import YieldPrediction
from services.prediction_service import PredictionService


class PredictionsModule:
    def __init__(self, service: PredictionService) -> None:
        self.service = service

    def predict_from_means(self, yield_df: pd.DataFrame) -> YieldPrediction:
        window = yield_df.tail(40)
        return self.service.predict(
            precipitation=float(window["precipitation"].mean()),
            specific_humidity=float(window["specific_humidity"].mean()),
            relative_humidity=float(window["relative_humidity"].mean()),
            temperature=float(window["temperature"].mean()),
        )
