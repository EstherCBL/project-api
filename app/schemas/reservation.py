from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator


def para_horario_local(dt: datetime) -> datetime:
    # o SQLite não guarda fuso: datas com fuso (ex.: "Z" do Swagger) viram horário local sem fuso
    return dt.astimezone().replace(tzinfo=None) if dt.tzinfo else dt


class ReservationCreate(BaseModel):
    room_id: int = Field(gt=0)
    start: datetime
    end: datetime
    reason: str = Field(min_length=3, max_length=255)

    @model_validator(mode="after")
    def validar_datas(self):
        self.start = para_horario_local(self.start)
        self.end = para_horario_local(self.end)
        if self.end <= self.start:
            raise ValueError("O horário de término deve ser depois do horário de início.")
        if self.start < datetime.now():
            raise ValueError("Não é possível criar uma reserva no passado.")
        return self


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
