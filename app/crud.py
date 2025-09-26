# app/crud.py
from sqlalchemy.orm import Session
from . import models
from datetime import datetime
from typing import List


# -----------------------------
# Alerts
# -----------------------------
def create_alert(db: Session, alert_in):
    alert = models.Alert(
        title=alert_in.title,
        message=alert_in.message,
        severity=alert_in.severity,
        start_time=alert_in.start_time,
        expiry_time=alert_in.expiry_time,
        reminder_enabled=alert_in.reminder_enabled,
        visibility_type=alert_in.visibility_type,
        visibility_ids=alert_in.visibility_ids
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert


def update_alert(db: Session, alert_id: int, patch):
    alert = db.query(models.Alert).get(alert_id)
    if not alert:
        return None
    for k, v in patch.dict(exclude_unset=True).items():
        setattr(alert, k, v)
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert


def archive_alert(db: Session, alert_id: int):
    alert = db.query(models.Alert).get(alert_id)
    if not alert:
        return None
    alert.archived = True
    db.add(alert)
    db.commit()
    return alert


# -----------------------------
# Users & Teams
# -----------------------------
def get_users_by_team_ids(db: Session, team_ids: List[int]):
    return db.query(models.User).filter(models.User.team_id.in_(team_ids)).all()


def get_users_by_ids(db: Session, user_ids: List[int]):
    return db.query(models.User).filter(models.User.id.in_(user_ids)).all()


# -----------------------------
# Preferences & Deliveries
# -----------------------------
def get_or_create_pref(db: Session, user_id: int, alert_id: int):
    pref = db.query(models.UserAlertPreference).filter_by(user_id=user_id, alert_id=alert_id).first()
    if not pref:
        pref = models.UserAlertPreference(user_id=user_id, alert_id=alert_id, read=False)
        db.add(pref)
        db.commit()
        db.refresh(pref)
    return pref


def log_delivery(db: Session, user_id: int, alert_id: int):
    d = models.NotificationDelivery(alert_id=alert_id, user_id=user_id)
    db.add(d)
    db.commit()
    db.refresh(d)
    return d


def add_snooze_history(db: Session, user_id: int, alert_id: int, snoozed_until: datetime):
    s = models.SnoozeHistory(user_id=user_id, alert_id=alert_id, snoozed_until=snoozed_until)
    db.add(s)
    db.commit()
    db.refresh(s)
    return s


# -----------------------------
# Analytics
# -----------------------------
def analytics_summary(db: Session):
    total_alerts = db.query(models.Alert).count()
    deliveries = db.query(models.NotificationDelivery).count()
    reads = db.query(models.UserAlertPreference).filter_by(read=True).count()
    snoozes = db.query(models.SnoozeHistory).count()

    by_severity = {}
    for sev in models.SeverityEnum:
        by_severity[sev.value] = db.query(models.Alert).filter_by(severity=sev).count()

    return {
        "total_alerts": total_alerts,
        "deliveries": deliveries,
        "reads": reads,
        "snoozes": snoozes,
        "by_severity": by_severity
    }
