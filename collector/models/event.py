from sqlalchemy import Column, Integer, String
from database.database import Base

class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    server_name = Column(String)
    username = Column(String)
    event_id = Column(Integer)
    source_ip = Column(String)
    details = Column(String)