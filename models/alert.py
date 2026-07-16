from sqlalchemy import Column, Integer, String, DateTime, Boolean
from datetime import datetime, timedelta
from database.database import Base


class Alert(Base):

    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)

    timestamp = Column(
        DateTime,
        default=lambda: datetime.utcnow() + timedelta(hours=1)
    )

    event_id = Column(Integer)

    username = Column(String)

    server_name = Column(String)

    message = Column(String)

    severity = Column(String)

    acknowledged = Column(
        Boolean,
        default=False
    )