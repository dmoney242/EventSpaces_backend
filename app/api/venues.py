from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from decimal import Decimal
from app.db.base import get_db
from app.models.venue import Venue, VenueImage, VenueAvailability
from app.schemas.venue import Venue as VenueSchema, VenueCreate, VenueUpdate, VenueImage, VenueImageCreate, VenueAvailability, VenueAvailabilityCreate
from app.core.dependencies import get_current_active_user, get_current_admin_user
from app.models.user import User

router = APIRouter(prefix="/venues", tags=["venues"])


@router.get("/", response_model=List[VenueSchema])
def get_venues(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all active venues"""
    venues = db.query(Venue).filter(Venue.is_active == True).offset(skip).limit(limit).all()
    return venues


@router.get("/{venue_id}", response_model=VenueSchema)
def get_venue(venue_id: int, db: Session = Depends(get_db)):
    """Get a specific venue"""
    venue = db.query(Venue).filter(Venue.id == venue_id).first()
    if not venue:
        raise HTTPException(status_code=404, detail="Venue not found")
    return venue


@router.post("/", response_model=VenueSchema, status_code=status.HTTP_201_CREATED)
def create_venue(
    venue: VenueCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Create a new venue (admin only)"""
    db_venue = Venue(**venue.dict())
    db.add(db_venue)
    db.commit()
    db.refresh(db_venue)
    return db_venue


@router.put("/{venue_id}", response_model=VenueSchema)
def update_venue(
    venue_id: int,
    venue_update: VenueUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Update a venue (admin only)"""
    db_venue = db.query(Venue).filter(Venue.id == venue_id).first()
    if not db_venue:
        raise HTTPException(status_code=404, detail="Venue not found")
    
    update_data = venue_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_venue, field, value)
    
    db.commit()
    db.refresh(db_venue)
    return db_venue


@router.get("/{venue_id}/availability")
def get_venue_availability(
    venue_id: int,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db)
):
    """Get availability for a venue"""
    query = db.query(VenueAvailability).filter(VenueAvailability.venue_id == venue_id)
    
    if start_date:
        query = query.filter(VenueAvailability.date >= start_date)
    if end_date:
        query = query.filter(VenueAvailability.date <= end_date)
    
    availability = query.all()
    return availability


@router.post("/{venue_id}/images", response_model=VenueImage, status_code=status.HTTP_201_CREATED)
def add_venue_image(
    venue_id: int,
    image: VenueImageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Add an image to a venue (admin only)"""
    venue = db.query(Venue).filter(Venue.id == venue_id).first()
    if not venue:
        raise HTTPException(status_code=404, detail="Venue not found")
    
    db_image = VenueImage(**image.dict(), venue_id=venue_id)
    db.add(db_image)
    db.commit()
    db.refresh(db_image)
    return db_image

