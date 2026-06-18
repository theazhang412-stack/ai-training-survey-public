from datetime import datetime

from pydantic import BaseModel, Field


class OptimizeRequest(BaseModel):
    experience: str = Field(..., min_length=20, max_length=4000)
    target_role: str | None = Field(default=None, max_length=120)
    tone: str = Field(default="professional", max_length=80)


class OptimizedBullet(BaseModel):
    bullet: str
    star: str


class OptimizeResponse(BaseModel):
    results: list[OptimizedBullet] = Field(..., min_length=3, max_length=3)


class InternshipHistoryRecord(BaseModel):
    id: int
    raw_text: str
    ai_result: str
    created_at: datetime
