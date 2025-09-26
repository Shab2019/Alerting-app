# app/services/channels.py
"""
Notification delivery channels using the Strategy pattern.
"""

from abc import ABC, abstractmethod
from sqlalchemy.orm import Session


class NotificationChannel(ABC):
    @abstractmethod
    def send(self, db: Session, user, alert):
        """Send notification to a user for a given alert."""
        pass


class InAppChannel(NotificationChannel):
    def send(self, db: Session, user, alert):
        from ..crud import log_delivery, get_or_create_pref
        # Ensure preference row exists
        get_or_create_pref(db, user.id, alert.id)
        d = log_delivery(db, user.id, alert.id)
        print(f"[IN-APP] alert={alert.id} -> user={user.id} at {d.sent_at}")
        return d


class EmailChannel(NotificationChannel):
    def send(self, db: Session, user, alert):
        # Placeholder: integrate with SMTP or AWS SES here
        print(f"[EMAIL] would send '{alert.title}' to user {user.id}")
        return None


# Future channels: SMS, Push, Slack, etc.
