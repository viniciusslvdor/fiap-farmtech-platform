"""
Script de geração de base de dados fictícia.
"""
from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

SAMPLES_PER_CROP = 10000
SENSOR_POINTS = 24 * 180


def generate_farm_management() -> None:
    df = pd.DataFrame(
        [
            {"Cultura": "soja",  "area_m2": 12000.0, "Insumo": "calcario",     "Qtd Total": 520.0},
            {"Cultura": "arroz", "area_m2":  8000.0, "Insumo": "ureia",         "Qtd Total": 410.0},
            {"Cultura": "milho", "area_m2": 15000.0, "Insumo": "superfosfato",  "Qtd Total": 680.0},
            {"Cultura": "cana",  "area_m2": 20000.0, "Insumo": "potassio",      "Qtd Total": 850.0},
            {"Cultura": "trigo", "area_m2":  9500.0, "Insumo": "nitrogenio",    "Qtd Total": 375.0},
            {"Cultura": "cafe",  "area_m2": 11000.0, "Insumo": "calcario",      "Qtd Total": 490.0},
        ]
    )
    path = DATA_DIR / "farm_management.csv"
    df.to_csv(path, index=False)
    print(f"[OK] {path} ({len(df)} registros)")


def generate_crop_yield() -> None:
    """Gera base sintética grande e coerente para predição de produtividade."""
    rng = np.random.default_rng(seed=123)
    crops = ["soja", "arroz", "milho", "cana", "trigo", "cafe"]

    records = []
    for crop in crops:
        for _ in range(SAMPLES_PER_CROP):
            month = int(rng.integers(1, 13))

            season = np.sin((month - 1) / 12 * 2 * np.pi)

            precipitation = float(np.clip(rng.normal(2300 + 350 * season, 380), 1200, 3600))
            temperature = float(np.clip(rng.normal(26 + 3 * season, 2.6), 16, 36))
            relative_humidity = float(np.clip(rng.normal(80 + 6 * season, 7), 55, 98))

            specific_humidity = float(
                np.clip(9 + 0.18 * temperature + 0.055 * relative_humidity + rng.normal(0, 1.1), 8, 24)
            )

            expected_yield = (
                8600
                + 0.85 * (precipitation - 2200)
                + 120 * (specific_humidity - 16)
                + 24 * (relative_humidity - 80)
                - 95 * (temperature - 26)
            )
            noise = rng.normal(0, 180)
            final_yield = float(np.clip(expected_yield + noise, 3500, 17000))

            records.append(
                {
                    "Crop": crop,
                    "precipitation": round(precipitation, 2),
                    "specific_humidity": round(specific_humidity, 2),
                    "relative_humidity": round(relative_humidity, 2),
                    "temperature": round(temperature, 2),
                    "yield": round(final_yield, 2),
                }
            )

    df = pd.DataFrame(records)
    path = DATA_DIR / "crop_yield.csv"
    df.to_csv(path, index=False)
    print(f"[OK] {path} ({len(df)} registros)")


def generate_sensor_stream(points: int = SENSOR_POINTS) -> None:
    """Gera histórico grande de leituras de sensores (a cada hora)."""
    rng = np.random.default_rng(seed=42)
    now = datetime.now().replace(minute=0, second=0, microsecond=0)
    timestamps = [now - timedelta(hours=i) for i in range(points)][::-1]

    moisture = np.clip(58 + np.sin(np.linspace(0, 8, points)) * 18 + rng.normal(0, 5, points), 15, 95)
    rainfall = np.clip(rng.gamma(shape=1.3, scale=2.0, size=points), 0, 40)
    temperature = np.clip(24 + np.sin(np.linspace(0, 10, points)) * 7 + rng.normal(0, 1.2, points), 12, 40)
    soil_ph = np.clip(6.4 + rng.normal(0, 0.2, points), 5.1, 7.9)

    df = pd.DataFrame(
        {
            "timestamp": timestamps,
            "moisture": moisture.round(2),
            "rainfall": rainfall.round(2),
            "temperature": temperature.round(2),
            "soil_ph": soil_ph.round(2),
            "n": np.clip(40 + rng.normal(0, 4, points), 20, 60).round(2),
            "p": np.clip(29 + rng.normal(0, 3, points), 15, 45).round(2),
            "k": np.clip(46 + rng.normal(0, 5, points), 18, 70).round(2),
        }
    )
    df["crop"] = np.where((df.index // 24) % 2 == 0, "soja", "milho")
    df["irrigation_applied_ml"] = np.where(df["moisture"] < 42, (42 - df["moisture"]) * 22, 0).round(2)

    path = DATA_DIR / "sensor_stream.csv"
    df.to_csv(path, index=False)
    print(f"[OK] {path} ({len(df)} registros)")


if __name__ == "__main__":
    print("Gerando base de dados ficticia para FarmTech Platform...")
    generate_farm_management()
    generate_crop_yield()
    generate_sensor_stream()
    print("Concluido. Execute 'poetry run streamlit run src/app.py' para iniciar.")
