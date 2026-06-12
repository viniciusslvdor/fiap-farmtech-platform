from __future__ import annotations

from datetime import datetime

import pandas as pd

from models.entities import AlertEvent, IrrigationRecommendation, YieldPrediction
from repositories.alert_repository import AlertRepository
from services.aws_notification_service import AwsNotificationService


class AlertService:
    def __init__(self, repository: AlertRepository, notifier: AwsNotificationService) -> None:
        self._repository = repository
        self._notifier = notifier

    def evaluate_and_publish(
        self,
        sensor_row: pd.Series,
        irrigation: IrrigationRecommendation,
        prediction: YieldPrediction,
    ) -> list[AlertEvent]:
        alerts: list[AlertEvent] = []

        moisture = float(sensor_row["moisture"])
        rainfall = float(sensor_row["rainfall"])

        if moisture < 20:
            alerts.append(
                self._emit(
                    event_type="Baixa umidade do solo",
                    severity="CRITICAL",
                    source_module="irrigation",
                    message=f"Umidade do solo abaixo de 20% ({moisture:.1f}%).",
                    recommendation="Iniciar irrigacao nas proximas 2 horas e reavaliar em 30 minutos.",
                )
            )

        if rainfall < 0.5 and float(sensor_row["temperature"]) > 33:
            alerts.append(
                self._emit(
                    event_type="Risco de estiagem",
                    severity="HIGH",
                    source_module="climate",
                    message="Baixo indice de chuva com alta temperatura detectado.",
                    recommendation="Ajustar turno de irrigacao e priorizar talhoes mais sensiveis.",
                )
            )

        if prediction.risk_level in {"HIGH"}:
            alerts.append(
                self._emit(
                    event_type="Queda prevista de produtividade",
                    severity="HIGH",
                    source_module="predictions",
                    message=f"Produtividade prevista em {prediction.predicted_yield:.0f}, abaixo da faixa alvo.",
                    recommendation="Reforcar manejo de solo e revisar estrategia de irrigacao na semana atual.",
                )
            )

        if irrigation.risk_level in {"CRITICAL", "HIGH"} and irrigation.should_irrigate:
            alerts.append(
                self._emit(
                    event_type="Recomendacao de irrigacao emergencial",
                    severity=irrigation.risk_level,
                    source_module="irrigation",
                    message=f"Volume recomendado de irrigacao: {irrigation.recommended_ml:.0f} ml.",
                    recommendation=irrigation.reason,
                )
            )

        return alerts

    def _emit(
        self,
        event_type: str,
        severity: str,
        source_module: str,
        message: str,
        recommendation: str,
    ) -> AlertEvent:
        event = AlertEvent(
            event_type=event_type,
            severity=severity,
            message=message,
            recommendation=recommendation,
            event_time=datetime.now(),
            source_module=source_module,
        )
        sent = self._notifier.send_alert(event)
        self._repository.save(event, sent_to_aws=sent)
        return event
