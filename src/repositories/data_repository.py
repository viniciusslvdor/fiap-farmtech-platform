from __future__ import annotations

from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).parent.parent.parent / "data"


class DataRepository:
    def load_farm_management(self) -> pd.DataFrame:
        return pd.read_csv(DATA_DIR / "farm_management.csv")

    def load_crop_yield(self) -> pd.DataFrame:
        return pd.read_csv(DATA_DIR / "crop_yield.csv")

    def load_sensor_stream(self, points: int = 96) -> pd.DataFrame:
        df = pd.read_csv(DATA_DIR / "sensor_stream.csv", parse_dates=["timestamp"])
        return df.tail(points).reset_index(drop=True)
