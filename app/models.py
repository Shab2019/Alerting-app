from sqlalchemy import (
    Column, Integer, String, DateTime, Boolean, ForeignKey, JSON, Enum as SAEnum, func
)
from sqlalchemy.orm import relationship, declarative_base
from enum import Enum


Base = declarative_base()


class SeverityEnum(str, Enum):
    INFO = "Info"
    WARNING = "Warning"
    CRITICAL = "Critical"


class VisibilityEnum(str, Enum):
    ORG = "org"
    TEAM = "team"
    USER = "user"


class Team(Base):
    __tablename__ = "teams"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=True)
    team = relationship("Team")


class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    message = Column(String)
    severity = Column(SAEnum(SeverityEnum), default=SeverityEnum.INFO)
    delivery_type = Column(String, default="in_app")
    start_time = Column(DateTime, nullable=True)
    expiry_time = Column(DateTime, nullable=True)
    reminder_enabled = Column(Boolean, default=True)
    archived = Column(Boolean, default=False)
    visibility_type = Column(SAEnum(VisibilityEnum), default=VisibilityEnum.ORG)
    visibility_ids = Column(JSON, nullable=True) # list of team or user ids
    created_at = Column(DateTime, server_default=func.now())


class NotificationDelivery(Base):
    __tablename__ = "notification_deliveries"
    id = Column(Integer, primary_key=True, index=True)
    alert_id = Column(Integer, ForeignKey("alerts.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    sent_at = Column(DateTime, server_default=func.now())
    delivered = Column(Boolean, default=True)


class UserAlertPreference(Base):
    __tablename__ = "user_alert_prefs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    alert_id = Column(Integer, ForeignKey("alerts.id"))
    read = Column(Boolean, default=False)
    snoozed_until = Column(DateTime, nullable=True)


class SnoozeHistory(Base):
    __tablename__ = "snooze_history"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer)
    alert_id = Column(Integer)
    snoozed_at = Column(DateTime, server_default=func.now())
    snoozed_until = Column(DateTime)