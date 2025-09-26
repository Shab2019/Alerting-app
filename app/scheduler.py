# app/scheduler.py
from apscheduler.schedulers.background import BackgroundScheduler
from .database import get_db  # get_db is now in database.py

def my_job():
    db = next(get_db())  # example: use DB session
    print("Scheduler job running")

def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(my_job, 'interval', seconds=10)  # runs every 10 seconds
    scheduler.start()
    print("Scheduler started")
