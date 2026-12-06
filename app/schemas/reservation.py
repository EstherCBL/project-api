from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class ReservationCreate(BaseModel):
    room_id: int
    start: datetime
    end: datetime
    reason: str = Field(min_length=1, max_length=255)

class ReservationOut(BaseModel):
    id: int
    room_id: int
    user_id: int
    start: datetime
    end: datetime
    reason: str

    model_config = ConfigDict(from_attributes=True)

class ReservationPage(BaseModel):
    items: list[ReservationOut]
    page: int
    size: int
    total: int