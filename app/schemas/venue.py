from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from decimal import Decimal


class VenueImageBase(BaseModel):
    image_url: str
    alt_text: Optional[str] = None
    display_order: int = 0


class VenueImageCreate(VenueImageBase):
    venue_id: int


class VenueImage(VenueImageBase):
    id: int
    venue_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class VenueBase(BaseModel):
    name: str
    description: Optional[str] = None
    capacity: Optional[int] = None
    price_per_hour: Optional[Decimal] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    header_image_url: Optional[str] = None


class VenueCreate(VenueBase):
    pass


class VenueUpdate(VenueBase):
    name: Optional[str] = None
    is_active: Optional[bool] = None


class Venue(VenueBase):
    id: int
    is_active: bool
    images: List[VenueImage] = []
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class VenueAvailabilityBase(BaseModel):
    date: datetime
    is_available: bool = True


class VenueAvailabilityCreate(VenueAvailabilityBase):
    venue_id: int


class VenueAvailability(VenueAvailabilityBase):
    id: int
    venue_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

