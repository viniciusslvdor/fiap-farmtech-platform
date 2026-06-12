from __future__ import annotations

import pandas as pd


class AnalyticsService:
    def build_kpis(self, farm_df: pd.DataFrame, sensor_df: pd.DataFrame, yield_df: pd.DataFrame) -> dict[str, float]:
        """Constrói indicadores-chave de desempenho da fazenda."""
        total_area = float(farm_df["area_m2"].sum()) if not farm_df.empty and "area_m2" in farm_df.columns else 0.0
        avg_moisture = float(sensor_df["moisture"].mean()) if not sensor_df.empty else 0.0
        total_irrigation = float(sensor_df["irrigation_applied_ml"].sum()) if not sensor_df.empty else 0.0
        avg_temperature = float(sensor_df["temperature"].mean()) if not sensor_df.empty else 0.0
        avg_yield = float(yield_df["yield"].mean()) if not yield_df.empty and "yield" in yield_df.columns else 0.0

        stress_points = sensor_df[(sensor_df["moisture"] < 35) | (sensor_df["temperature"] > 34)] if not sensor_df.empty else pd.DataFrame()
        stress_ratio = float(len(stress_points) / max(1, len(sensor_df))) if not sensor_df.empty else 0.0

        return {
            "total_area": round(total_area, 2),
            "avg_moisture": round(avg_moisture, 2),
            "total_irrigation_ml": round(total_irrigation, 2),
            "avg_temperature": round(avg_temperature, 2),
            "avg_yield": round(avg_yield, 2),
            "stress_ratio": round(stress_ratio * 100, 2),
        }

    def historical_summary(self, sensor_df: pd.DataFrame) -> pd.DataFrame:
        daily = sensor_df.copy()
        daily["date"] = pd.to_datetime(daily["timestamp"]).dt.date
        return (
            daily.groupby("date", as_index=False)
            .agg(
                moisture=("moisture", "mean"),
                temperature=("temperature", "mean"),
                rainfall=("rainfall", "sum"),
                irrigation_ml=("irrigation_applied_ml", "sum"),
            )
            .sort_values("date")
        )
