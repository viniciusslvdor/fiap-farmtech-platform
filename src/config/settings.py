from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


BASE_DIR = Path(__file__).resolve().parents[2]
WORKSPACE_DIR = BASE_DIR.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "farmtech_platform.db"


@dataclass(frozen=True)
class AwsSettings:
    region: str
    sns_topic_arn: str
    alert_email: str
    alert_sms: str
    enable_sns: bool


@dataclass(frozen=True)
class PlatformSettings:
    aws: AwsSettings



def _to_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y"}


SETTINGS = PlatformSettings(
    aws=AwsSettings(
        region=os.getenv("AWS_REGION", "sa-east-1"),
        sns_topic_arn=os.getenv("AWS_SNS_TOPIC_ARN", ""),
        alert_email=os.getenv("ALERT_EMAIL", ""),
        alert_sms=os.getenv("ALERT_SMS", ""),
        enable_sns=_to_bool(os.getenv("ENABLE_AWS_SNS"), default=False),
    )
)
