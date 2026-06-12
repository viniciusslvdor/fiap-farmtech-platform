from __future__ import annotations

import pandas as pd

from services.analytics_service import AnalyticsService


class AnalyticsModule:
    def __init__(self) -> None:
        self.service = AnalyticsService()

    def historical(self, sensor_df: pd.DataFrame) -> pd.DataFrame:
        return self.service.historical_summary(sensor_df)
