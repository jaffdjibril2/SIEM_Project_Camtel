import models.alert
from models.alert import Alert

from fastapi import FastAPI, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from fastapi.templating import Jinja2Templates

from sqlalchemy.orm import Session

from database.database import engine, Base, SessionLocal

from schemas.event_schema import EventCreate

from models.event import Event

from auth import verifier_identifiants


Base.metadata.create_all(bind=engine)

app = FastAPI(title="SIEM Collector")

templates = Jinja2Templates(directory="templates")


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
def receive_event(
    event: EventCreate,
    db: Session = Depends(get_db)
):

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

    critical_events = {

        1102: (
            "Audit Log Cleared",
            "Critical"
        ),

        4720: (
            "New User Account Created",
            "High"
        ),

        4732: (
            "User Added To Administrators Group",
            "High"
        ),

        4625: (
            "Failed Logon Attempt",
            "Medium"
        ),

        4672: (
            "Administrator Privileges Assigned",
            "High"
        )

    }

    if event.event_id in critical_events:

        message, severity = critical_events[event.event_id]

        alert = Alert(
            event_id=event.event_id,
            username=event.username,
            server_name=event.server_name,
            message=message,
            severity=severity
        )

        db.add(alert)
        db.commit()

    return {
        "message": "Event received successfully",
        "id": new_event.id
    }


@app.get("/events")
def get_events(
    db: Session = Depends(get_db)
):

    events = db.query(Event)\
        .order_by(Event.id.desc())\
        .all()

    result = []

    for event in events:

        result.append({
            "id": event.id,
            "server_name": event.server_name,
            "username": event.username,
            "event_id": event.event_id,
            "source_ip": event.source_ip,
            "details": event.details
        })

    return result


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(
    request: Request,
    username: str = "",
    server: str = "",
    event_id: int | None = None,
    db: Session = Depends(get_db),
    utilisateur: str = Depends(verifier_identifiants)
):

    query = db.query(Event)

    if username:
        query = query.filter(
            Event.username.contains(username)
        )

    if server:
        query = query.filter(
            Event.server_name.contains(server)
        )

    if event_id:
        query = query.filter(
            Event.event_id == event_id
        )

    events = query.order_by(
        Event.id.desc()
    ).all()

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "events": events,
            "username": username,
            "server": server,
            "event_id": event_id
        }
    )


@app.get("/alerts", response_class=HTMLResponse)
def alerts_page(
    request: Request,
    db: Session = Depends(get_db),
    utilisateur: str = Depends(verifier_identifiants)
):

    alerts = db.query(Alert)\
        .order_by(Alert.id.desc())\
        .all()

    return templates.TemplateResponse(
        request=request,
        name="alerts.html",
        context={
            "alerts": alerts
        }
    )


@app.get("/acknowledge/{alert_id}")
def acknowledge_alert(alert_id: int):

    db = SessionLocal()

    alert = db.query(Alert)\
        .filter(Alert.id == alert_id)\
        .first()

    if alert:
        alert.acknowledged = True
        db.commit()

    db.close()

    return RedirectResponse(
        url="/alerts",
        status_code=303
    )