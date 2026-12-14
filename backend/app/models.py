from typing import Optional
import uuid
from datetime import datetime, timezone

from pydantic import NaiveDatetime
from sqlalchemy import Column
from sqlmodel import Field, SQLModel, JSON


def utc_now_naive() -> datetime:
    # UTC time without tzinfo, matching the existing "timestamp without time zone" columns
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True, index=True)
    email: str = Field(index=True, unique=True)
    password_hash: Optional[str] = Field(default=None)
    full_name: Optional[str] = None
    role: str = Field(default="user")  # 'user' or 'admin'
    created_at: NaiveDatetime = Field(default_factory=utc_now_naive)
    auth_provider: str = Field(default="email")


class Document(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    filename: str
    file_size: int
    content_type: str
    file_path: str
    status: str = Field(default="pending")
    user_id: uuid.UUID = Field(foreign_key="user.id")
    created_at: NaiveDatetime = Field(default_factory=utc_now_naive)
    text_content: Optional[str] = Field(default=None, nullable=True)
    vector: Optional[list[float]] = Field(default=None, sa_column=Column(JSON))
    risk_score: int = Field(default=0)
