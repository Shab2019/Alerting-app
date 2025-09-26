from .main import get_db, engine
from .models import Base, Team, User, Alert
from datetime import datetime, timedelta

# Create tables if not already
Base.metadata.create_all(bind=engine)

def seed():
    db = next(get_db())

    # Clear old data
    db.query(User).delete()
    db.query(Team).delete()
    db.query(Alert).delete()
    db.commit()

    # Teams
    t1 = Team(name="Engineering")
    t2 = Team(name="Marketing")
    db.add_all([t1, t2])
    db.commit()

    # Users
    u1 = User(name="Alice", team_id=t1.id)
    u2 = User(name="Bob", team_id=t1.id)
    u3 = User(name="Carol", team_id=t2.id)
    db.add_all([u1, u2, u3])
    db.commit()

    # Alerts
    a1 = Alert(
        title="DB outage",
        message="Primary DB latency increased",
        severity="Critical",
        start_time=datetime.utcnow(),
        expiry_time=datetime.utcnow() + timedelta(days=1),
        visibility_type="team",
        visibility_ids=[t1.id]
    )
    a2 = Alert(
        title="Maintenance",
        message="Scheduled maintenance tonight",
        severity="Info",
        start_time=datetime.utcnow(),
        expiry_time=datetime.utcnow() + timedelta(days=2),
        visibility_type="org",
        visibility_ids=None
    )
    db.add_all([a1, a2])
    db.commit()

    print("✅ Seeded teams, users, and alerts")
    db.close()


if __name__ == "__main__":
    seed()
