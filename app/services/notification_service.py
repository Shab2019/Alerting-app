# app/services/notification_service.py
"""
Business logic for alerts and reminders.
"""

from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from .channels import InAppChannel, EmailChannel
from .. import models
from ..crud import (
    get_users_by_team_ids,
    get_users_by_ids,
    get_or_create_pref,
    log_delivery,
    add_snooze_history,
)


class NotificationService:
    def __init__(self, db: Session):
        self.db = db
        self.channels = {
            "in_app": InAppChannel(),
            "email": EmailChannel(),
        }

    def resolve_audience(self, alert: models.Alert):
        if alert.visibility_type == models.VisibilityEnum.ORG:
            return self.db.query(models.User).all()
        elif alert.visibility_type == models.VisibilityEnum.TEAM:
            return get_users_by_team_ids(self.db, alert.visibility_ids or [])
        else:
            return get_users_by_ids(self.db, alert.visibility_ids or [])

    def last_delivery(self, user_id: int, alert_id: int):
        return (
            self.db.query(models.NotificationDelivery)
            .filter_by(user_id=user_id, alert_id=alert_id)
            .order_by(models.NotificationDelivery.sent_at.desc())
            .first()
        )

    def should_send(self, user, alert: models.Alert) -> bool:
        now = datetime.utcnow()
        if alert.archived or not alert.reminder_enabled:
            return False
        if alert.start_time and now < alert.start_time:
            return False
        if alert.expiry_time and now >= alert.expiry_time:
            return False

        pref = (
            self.db.query(models.UserAlertPreference)
            .filter_by(user_id=user.id, alert_id=alert.id)
            .first()
        )
        if pref and pref.snoozed_until and pref.snoozed_until > now:
            return False

        last = self.last_delivery(user.id, alert.id)
        if not last:
            return True
        return (now - last.sent_at) >= timedelta(hours=2)

    def send_to_user(self, user, alert: models.Alert):
        channel = self.channels.get(alert.delivery_type, self.channels["in_app"])
        return channel.send(self.db, user, alert)

    def trigger_for_alert(self, alert: models.Alert):
        users = self.resolve_audience(alert)
        sent = 0
        for u in users:
            if self.should_send(u, alert):
                self.send_to_user(u, alert)
                sent += 1
        return sent

    def trigger_reminders(self):
        now = datetime.utcnow()
        alerts = (
            self.db.query(models.Alert)
            .filter(
                models.Alert.archived == False,
                models.Alert.reminder_enabled == True,
                ((models.Alert.start_time == None) | (models.Alert.start_time <= now)),
                ((models.Alert.expiry_time == None) | (models.Alert.expiry_time > now)),
            )
            .all()
        )
        total_sent = 0
        for a in alerts:
            total_sent += self.trigger_for_alert(a)
        return total_sent

    def snooze_for_user(self, user_id: int, alert_id: int, snoozed_until: datetime):
        pref = get_or_create_pref(self.db, user_id, alert_id)
        pref.snoozed_until = snoozed_until
        self.db.add(pref)
        self.db.commit()
        add_snooze_history(self.db, user_id, alert_id, snoozed_until)
        return pref
