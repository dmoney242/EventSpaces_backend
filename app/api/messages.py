from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db.base import get_db
from app.models.message import Message
from app.models.booking import Booking, BookingStatus
from app.schemas.message import Message as MessageSchema, MessageCreate
from app.core.dependencies import get_current_active_user, get_current_admin_user
from app.models.user import User, UserRole
from app.services.notification import notify_new_message

router = APIRouter(prefix="/messages", tags=["messages"])


@router.post("/", response_model=MessageSchema, status_code=status.HTTP_201_CREATED)
async def create_message(
    message: MessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new message"""
    # If booking_id is provided, verify booking exists and user has access
    if message.booking_id:
        booking = db.query(Booking).filter(Booking.id == message.booking_id).first()
        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")
        
        # Only allow messages if booking exists (inquiry has been made)
        if booking.customer_id != current_user.id and current_user.role != UserRole.ADMIN:
            raise HTTPException(status_code=403, detail="Not authorized")
        
        # Set recipient based on role
        if current_user.role == UserRole.ADMIN:
            recipient_id = booking.customer_id
        else:
            recipient_id = None  # Admin will see it
    
    db_message = Message(
        booking_id=message.booking_id,
        sender_id=current_user.id,
        recipient_id=message.recipient_id or recipient_id if message.booking_id else None,
        content=message.content
    )
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    
    # Send notifications
    if db_message.recipient_id:
        recipient = db.query(User).filter(User.id == db_message.recipient_id).first()
        if recipient:
            sender_name = f"{current_user.first_name} {current_user.last_name}".strip() or current_user.email
            await notify_new_message(
                recipient_email=recipient.email,
                recipient_phone=recipient.phone,
                sender_name=sender_name,
                message_preview=message.content
            )
    
    return db_message


@router.get("/", response_model=List[MessageSchema])
def get_messages(
    booking_id: int = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get messages for current user"""
    query = db.query(Message)
    
    if current_user.role == UserRole.ADMIN:
        # Admin sees all messages
        if booking_id:
            query = query.filter(Message.booking_id == booking_id)
    else:
        # Customers see their own messages
        query = query.filter(
            (Message.sender_id == current_user.id) | (Message.recipient_id == current_user.id)
        )
        if booking_id:
            query = query.filter(Message.booking_id == booking_id)
    
    messages = query.order_by(Message.created_at.desc()).all()
    return messages


@router.put("/{message_id}/read", response_model=MessageSchema)
def mark_message_read(
    message_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Mark a message as read"""
    message = db.query(Message).filter(Message.id == message_id).first()
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")
    
    if message.recipient_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    message.is_read = True
    db.commit()
    db.refresh(message)
    return message

