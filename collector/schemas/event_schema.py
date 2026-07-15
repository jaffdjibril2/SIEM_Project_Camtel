from pydantic import BaseModel

class EventCreate(BaseModel):
    server_name: str
    username: str
    event_id: int
    source_ip: str
    details: str