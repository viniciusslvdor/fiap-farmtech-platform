from __future__ import annotations

import pandas as pd


class ClimateModule:
    def latest_climate(self, sensor_df: pd.DataFrame) -> dict[str, float]:
        latest = sensor_df.iloc[-1]
        return {
            "temperature": float(latest["temperature"]),
            "rainfall": float(latest["rainfall"]),
            "soil_ph": float(latest["soil_ph"]),
        }

    def drought_probability(self, sensor_df: pd.DataFrame) -> float:
        dry = sensor_df[(sensor_df["rainfall"] < 1.0) & (sensor_df["temperature"] > 31)]
        return round((len(dry) / max(1, len(sensor_df))) * 100, 2)
