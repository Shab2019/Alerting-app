# app/main.py
from fastapi import FastAPI

app = FastAPI(title="Alerting APP")

# Import and start the scheduler after app is created
from .scheduler import start_scheduler

start_scheduler()

@app.get("/")
def read_root():
    return {"message": "Alerting APP is running"}
