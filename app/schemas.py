from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum


class SeverityEnum(str, Enum):
    INFO = "Info"
    WARNING = "Warning"
    CRITICAL = "Critical"


class VisibilityEnum(str, Enum):
    ORG = "org"
    TEAM = "team"
    USER = "user"


class AlertCreate(BaseModel):
    title: str
    message: str
    severity: SeverityEnum = SeverityEnum.INFO
    start_time: Optional[datetime] = None
    expiry_time: Optional[datetime] = None
    reminder_enabled: bool = True
    visibility_type: VisibilityEnum = VisibilityEnum.ORG
    visibility_ids: Optional[List[int]] = None


class AlertUpdate(BaseModel):
    title: Optional[str]
    message: Optional[str]
    severity: Optional[SeverityEnum]
    start_time: Optional[datetime]
    expiry_time: Optional[datetime]
    reminder_enabled: Optional[bool]
    visibility_type: Optional[VisibilityEnum]
    visibility_ids: Optional[List[int]]


class AnalyticsOut(BaseModel):
    total_alerts: int
    deliveries: int
    reads: int
    snoozes: int
    by_severity: dict