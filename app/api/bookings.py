from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from decimal import Decimal
from app.db.base import get_db
from app.models.booking import Booking, BookingStatus, Payment
from app.models.venue import Venue
from app.schemas.booking import Booking as BookingSchema, BookingCreate, BookingUpdate, Payment as PaymentSchema, PaymentCreate
from app.core.dependencies import get_current_active_user, get_current_admin_user
from app.models.user import User

router = APIRouter(prefix="/bookings", tags=["bookings"])


def calculate_booking_price(venue: Venue, start_date: datetime, end_date: datetime) -> tuple[Decimal, Decimal]:
    """Calculate total price and deposit (50% by default)"""
    if not venue.price_per_hour:
        raise HTTPException(status_code=400, detail="Venue pricing not configured")
    
    hours = (end_date - start_date).total_seconds() / 3600
    total_price = Decimal(str(hours)) * venue.price_per_hour
    deposit_amount = total_price * Decimal("0.5")
    return total_price, deposit_amount


@router.post("/", response_model=BookingSchema, status_code=status.HTTP_201_CREATED)
def create_booking(
    booking: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new booking inquiry"""
    venue = db.query(Venue).filter(Venue.id == booking.venue_id).first()
    if not venue:
        raise HTTPException(status_code=404, detail="Venue not found")
    
    # Calculate pricing
    total_price, deposit_amount = calculate_booking_price(
        venue, booking.start_date, booking.end_date
    )
    
    db_booking = Booking(
        venue_id=booking.venue_id,
        customer_id=current_user.id,
        start_date=booking.start_date,
        end_date=booking.end_date,
        total_price=total_price,
        deposit_amount=deposit_amount,
        notes=booking.notes,
        status=BookingStatus.PENDING
    )
    db.add(db_booking)
    db.commit()
    db.refresh(db_booking)
    return db_booking


@router.get("/my-bookings", response_model=List[BookingSchema])
def get_my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get current user's bookings"""
    bookings = db.query(Booking).filter(Booking.customer_id == current_user.id).all()
    return bookings


@router.get("/pending", response_model=List[BookingSchema])
def get_pending_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Get pending bookings (admin only)"""
    bookings = db.query(Booking).filter(Booking.status == BookingStatus.PENDING).all()
    return bookings


@router.put("/{booking_id}/approve", response_model=BookingSchema)
def approve_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Approve a booking (admin only)"""
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    booking.status = BookingStatus.APPROVED
    db.commit()
    db.refresh(booking)
    return booking


@router.put("/{booking_id}/reject", response_model=BookingSchema)
def reject_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Reject a booking (admin only)"""
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    booking.status = BookingStatus.REJECTED
    db.commit()
    db.refresh(booking)
    return booking


@router.post("/{booking_id}/payment", response_model=PaymentSchema, status_code=status.HTTP_201_CREATED)
def create_payment(
    booking_id: int,
    payment: PaymentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a payment for a booking"""
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    if booking.customer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    if booking.status != BookingStatus.APPROVED:
        raise HTTPException(status_code=400, detail="Booking must be approved before payment")
    
    db_payment = Payment(
        booking_id=booking_id,
        amount=payment.amount,
        payment_method=payment.payment_method,
        transaction_id=payment.transaction_id,
        status="completed"
    )
    db.add(db_payment)
    
    # Update booking
    booking.deposit_paid = True
    booking.status = BookingStatus.PAID
    
    db.commit()
    db.refresh(db_payment)
    return db_payment

