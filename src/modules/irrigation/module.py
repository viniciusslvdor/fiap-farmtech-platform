from __future__ import annotations

from services.irrigation_service import IrrigationService


class IrrigationModule:
    def __init__(self) -> None:
        self.service = IrrigationService()

    def recommend(self, moisture: float, rainfall: float, temperature: float):
        return self.service.recommend(moisture, rainfall, temperature)
