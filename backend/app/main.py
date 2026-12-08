import os

import psycopg

from fastapi import FastAPI, HTTPException, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Monitor
from app.schemas.monitor import MonitorCreate, MonitorResponse


app = FastAPI(title="Uptime Monitor API")

DATABASE_URL = os.getenv("DATABASE_URL")


@app.get("/")
def root():
    return {
        "service": "uptime-monitor",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/health/db")
def database_health():
    try:
        with psycopg.connect(DATABASE_URL, connect_timeout=3) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()

        return {"database": "connected"}

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )


@app.post(
    "/monitors",
    response_model=MonitorResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_monitor(
    monitor: MonitorCreate,
    db: Session = Depends(get_db),
):
    db_monitor = Monitor(
        name=monitor.name,
        url=str(monitor.url),
        check_interval=monitor.check_interval,
    )

    db.add(db_monitor)
    db.commit()
    db.refresh(db_monitor)

    return db_monitor

@app.get(
    "/monitors",
    response_model=list[MonitorResponse],
)
def get_monitors(
    db: Session = Depends(get_db),
):
    monitors = db.query(Monitor).all()

    return monitors

@app.get(
    "/monitors/{monitor_id}",
    response_model=MonitorResponse,
)
def get_monitor(
    monitor_id: int,
    db: Session = Depends(get_db),
):
    monitor = db.query(Monitor).filter(
        Monitor.id == monitor_id
    ).first()

    if monitor is None:
        raise HTTPException(
            status_code=404,
            detail="Monitor not found",
        )

    return monitor


@app.delete(
    "/monitors/{monitor_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_monitor(
    monitor_id: int,
    db: Session = Depends(get_db),
):
    monitor = db.query(Monitor).filter(
        Monitor.id == monitor_id
    ).first()

    if monitor is None:
        raise HTTPException(
            status_code=404,
            detail="Monitor not found",
        )

    db.delete(monitor)
    db.commit()
