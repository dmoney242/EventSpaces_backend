from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from decimal import Decimal
from app.models.booking import BookingStatus


class BookingBase(BaseModel):
    start_date: datetime
    end_date: datetime
    notes: Optional[str] = None


class BookingCreate(BookingBase):
    venue_id: int


class BookingUpdate(BaseModel):
    status: Optional[BookingStatus] = None
    notes: Optional[str] = None


class Booking(BookingBase):
    id: int
    venue_id: int
    customer_id: int
    total_price: Decimal
    deposit_amount: Decimal
    deposit_paid: bool
    status: BookingStatus
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class PaymentBase(BaseModel):
    amount: Decimal
    payment_method: Optional[str] = None
    transaction_id: Optional[str] = None


class PaymentCreate(PaymentBase):
    booking_id: int


class Payment(PaymentBase):
    id: int
    booking_id: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

