from __future__ import annotations

from typing import Iterable

import boto3

from config.settings import AwsSettings
from models.entities import AlertEvent


class AwsNotificationService:
    def __init__(self, settings: AwsSettings) -> None:
        self._settings = settings
        self._sns_client = None

    def _client(self):
        if self._sns_client is None:
            self._sns_client = boto3.client("sns", region_name=self._settings.region)
        return self._sns_client

    def send_alert(self, alert: AlertEvent) -> bool:
        if not self._settings.enable_sns:
            return False

        if not self._settings.sns_topic_arn:
            return False

        message = (
            f"Evento: {alert.event_type}\n"
            f"Severidade: {alert.severity}\n"
            f"Modulo: {alert.source_module}\n"
            f"Ocorrencia: {alert.event_time.isoformat(timespec='seconds')}\n"
            f"Descricao: {alert.message}\n"
            f"Recomendacao: {alert.recommendation}"
        )

        subject = f"FarmTech Alert | {alert.severity} | {alert.event_type}"

        try:
            self._client().publish(
                TopicArn=self._settings.sns_topic_arn,
                Subject=subject[:100],
                Message=message,
            )
            return True
        except Exception:
            return False

    def ensure_subscriptions(self) -> list[str]:
        if not self._settings.enable_sns or not self._settings.sns_topic_arn:
            return []

        subscriptions: list[str] = []
        if self._settings.alert_email:
            subscriptions.append(self._subscribe("email", self._settings.alert_email))
        if self._settings.alert_sms:
            subscriptions.append(self._subscribe("sms", self._settings.alert_sms))
        return [value for value in subscriptions if value]

    def _subscribe(self, protocol: str, endpoint: str) -> str:
        try:
            response = self._client().subscribe(
                TopicArn=self._settings.sns_topic_arn,
                Protocol=protocol,
                Endpoint=endpoint,
                ReturnSubscriptionArn=True,
            )
            return str(response.get("SubscriptionArn", ""))
        except Exception:
            return ""
