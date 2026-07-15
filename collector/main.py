from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from database.database import engine, Base, SessionLocal
import models.event

from schemas.event_schema import EventCreate
from models.event import Event

Base.metadata.create_all(bind=engine)

app = FastAPI(title="SIEM Collector")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
def home():
    return {
        "message": "Welcome to SIEM Collector",
        "status": "Running"
    }


@app.post("/events")
def receive_event(event: EventCreate, db: Session = Depends(get_db)):
    new_event = Event(
        server_name=event.server_name,
        username=event.username,
        event_id=event.event_id,
        source_ip=event.source_ip,
        details=event.details
    )

    db.add(new_event)
    db.commit()
    db.refresh(new_event)

    return {
        "message": "Event received successfully",
        "id": new_event.id
    }
@app.get("/events")
def get_events(db: Session = Depends(get_db)):
    return db.query(Event).all()

@app.get("/events")
def get_events(db: Session = Depends(get_db)):
    return db.query(Event).all()