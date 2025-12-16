from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class MessageBase(BaseModel):
    content: str


class MessageCreate(MessageBase):
    booking_id: Optional[int] = None
    recipient_id: Optional[int] = None


class Message(MessageBase):
    id: int
    booking_id: Optional[int] = None
    sender_id: int
    recipient_id: Optional[int] = None
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True

