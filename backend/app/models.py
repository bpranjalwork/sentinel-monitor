from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime

class StatusLog(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    
    # FOREIGN KEY: Connects this log specifically to one monitor
    monitor_id: int = Field(default=None, foreign_key="monitor.id")
    
    status_code: int
    timestamp: datetime = Field(default_factory=datetime.now)

    # RELATIONSHIP: Links back to the parent Monitor object
    monitor: Optional["Monitor"] = Relationship(back_populates="logs")

class Monitor(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str 
    url: str 
    interval: int = 60 
    is_active: bool = True
    last_status: Optional[int] = None
    last_check: Optional[datetime] = None

    # RELATIONSHIP: This tells SQLModel that one Monitor can have many Logs
    # cascade_delete=True ensures logs are deleted if the monitor is deleted
    logs: List[StatusLog] = Relationship(back_populates="monitor", cascade_delete=True)


# --- DATA TRANSFER OBJECTS (DTOs) FOR THE API ---
# These classes are used to structure the JSON response

class StatusLogRead(SQLModel):
    status_code: int
    timestamp: datetime

class MonitorReadWithLogs(SQLModel): # Change (Monitor) to (SQLModel) here
    id: int
    name: str
    url: str
    interval: int
    is_active: bool
    last_status: Optional[int] = None
    last_check: Optional[datetime] = None
    logs: List[StatusLogRead] = [] # Now this won't cause a SQLAlchemy error