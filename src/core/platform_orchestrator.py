from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from config.settings import SETTINGS
from database.db import init_database
from repositories.alert_repository import AlertRepository
from repositories.data_repository import DataRepository
from services.alert_service import AlertService
from services.analytics_service import AnalyticsService
from services.aws_notification_service import AwsNotificationService
from services.irrigation_service import IrrigationService
from services.prediction_service import PredictionService


@dataclass
class PlatformContext:
    farm_df: pd.DataFrame
    yield_df: pd.DataFrame
    sensor_df: pd.DataFrame
    kpis: dict[str, float]


class PlatformOrchestrator:
    def __init__(self) -> None:
        init_database()

        self.data_repository = DataRepository()
        self.alert_repository = AlertRepository()
        self.notifier = AwsNotificationService(SETTINGS.aws)

        self.irrigation_service = IrrigationService()
        self.prediction_service = PredictionService()
        self.analytics_service = AnalyticsService()
        self.alert_service = AlertService(self.alert_repository, self.notifier)

    def bootstrap(self) -> PlatformContext:
        farm_df = self.data_repository.load_farm_management()
        yield_df = self.data_repository.load_crop_yield()
        sensor_df = self.data_repository.load_sensor_stream(points=120)

        if SETTINGS.aws.enable_sns:
            self.notifier.ensure_subscriptions()

        self.prediction_service.fit(yield_df)
        kpis = self.analytics_service.build_kpis(farm_df, sensor_df, yield_df)

        return PlatformContext(
            farm_df=farm_df,
            yield_df=yield_df,
            sensor_df=sensor_df,
            kpis=kpis,
        )

    def run_alerts(self, context: PlatformContext) -> int:
        latest = context.sensor_df.iloc[-1]

        irrigation = self.irrigation_service.recommend(
            moisture=float(latest["moisture"]),
            rainfall_forecast=float(latest["rainfall"]),
            temperature=float(latest["temperature"]),
        )

        prediction = self.prediction_service.predict(
            precipitation=float(context.yield_df["precipitation"].tail(30).mean()),
            specific_humidity=float(context.yield_df["specific_humidity"].tail(30).mean()),
            relative_humidity=float(context.yield_df["relative_humidity"].tail(30).mean()),
            temperature=float(context.yield_df["temperature"].tail(30).mean()),
        )

        alerts = self.alert_service.evaluate_and_publish(latest, irrigation, prediction)
        return len(alerts)
