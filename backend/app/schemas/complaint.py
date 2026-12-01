
from datetime import datetime, timezone
from pydantic import BaseModel, Field


class ComplaintCreate(BaseModel):
    description: str = Field(min_length=10, max_length=2000)
    department: str = Field(min_length=2, max_length=100)
    category: str | None = None
    ward: str | None = None

    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


class ComplaintResponse(BaseModel):
    id: int
    description: str
    department: str
    category: str | None
    ward: str | None
    latitude: float | None
    longitude: float | None
    created_at: str
    status: str
