from __future__ import annotations

from models.entities import IrrigationRecommendation


class IrrigationService:
    def recommend(self, moisture: float, rainfall_forecast: float, temperature: float) -> IrrigationRecommendation:
        evap_factor = max(0.8, min(1.4, temperature / 25.0))

        if moisture < 30:
            base_ml = 1800
            risk_level = "CRITICAL"
            reason = "Solo com umidade critica e risco de estresse hidrico."
        elif moisture < 45:
            base_ml = 1100
            risk_level = "HIGH"
            reason = "Umidade abaixo do ideal para manutencao da cultura."
        elif moisture < 60:
            base_ml = 500
            risk_level = "MEDIUM"
            reason = "Umidade moderada, irrigacao preventiva recomendada."
        else:
            base_ml = 0
            risk_level = "LOW"
            reason = "Umidade adequada, sem necessidade imediata de irrigacao."

        if rainfall_forecast >= 10:
            base_ml *= 0.25
            reason += " Previsao de chuva relevante para as proximas horas."

        recommended_ml = round(base_ml * evap_factor, 2)
        should_irrigate = recommended_ml > 100

        return IrrigationRecommendation(
            recommended_ml=recommended_ml,
            risk_level=risk_level,
            reason=reason,
            should_irrigate=should_irrigate,
        )
