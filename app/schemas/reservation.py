from datetime import datetime, timezone
from pydantic import BaseModel, ConfigDict, Field, model_validator


def _to_naive(dt: datetime) -> datetime:
    """Converte datas com fuso horário (ex: Z do Swagger) para naive UTC para evitar erro no SQLite."""
    if dt.tzinfo is not None:
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


class ReservationCreate(BaseModel):
    room_id: int = Field(..., gt=0)
    start: datetime
    end: datetime
    reason: str = Field(..., min_length=3, max_length=255)

    @model_validator(mode="after")
    def validate_dates(self):
        agora = datetime.now(timezone.utc).replace(tzinfo=None)
        inicio = _to_naive(self.start)
        fim = _to_naive(self.end)

        if fim <= inicio:
            raise ValueError("O horário de término deve ser posterior ao horário de início.")

        if inicio < agora:
            raise ValueError("Não é possível criar uma reserva no passado.")

        self.start = inicio
        self.end = fim
        return self


class ReservationOut(BaseModel):
    id: int
    room_id: int
    user_id: int
    start: datetime
    end: datetime
    reason: str

    model_config = ConfigDict(from_attributes=True)