from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select
from typing import List  # <--- ADDED THIS
from .database import init_db, get_session
from .models import Monitor, MonitorReadWithLogs # CLEANED UP IMPORTS
from arq import create_pool
from sqlalchemy.orm import selectinload

app = FastAPI(title="Sentinel Monitor API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def on_startup():
    init_db()
    app.state.redis = await create_pool()

@app.post("/monitors")
async def add_monitor(monitor: Monitor, session: Session = Depends(get_session)):
    session.add(monitor)
    session.commit()
    session.refresh(monitor)
    await app.state.redis.enqueue_job('check_website', monitor.id)
    return monitor

@app.get("/monitors", response_model=List[MonitorReadWithLogs])
def list_monitors(session: Session = Depends(get_session)):
    # selectinload is the magic that fetches the logs from the other table
    statement = select(Monitor).options(selectinload(Monitor.logs))
    return session.exec(statement).all()

@app.delete("/monitors/{monitor_id}")
def delete_monitor(monitor_id: int, session: Session = Depends(get_session)):
    monitor = session.get(Monitor, monitor_id)
    if not monitor:
        return {"error": "Monitor not found"}
    session.delete(monitor)
    session.commit()
    return {"message": f"Monitor {monitor_id} decommissioned"}