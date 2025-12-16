from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.db.base import get_db
from app.models.cms import BlogPost, SEO, Contact, RentalAgreement
from app.core.dependencies import get_current_admin_user
from app.models.user import User
from pydantic import BaseModel

router = APIRouter(prefix="/cms", tags=["cms"])


# Blog Post Schemas
class BlogPostBase(BaseModel):
    title: str
    slug: str
    content: Optional[str] = None
    excerpt: Optional[str] = None
    featured_image_url: Optional[str] = None
    is_published: bool = False


class BlogPostCreate(BlogPostBase):
    pass


class BlogPostUpdate(BlogPostBase):
    title: Optional[str] = None
    slug: Optional[str] = None


class BlogPostSchema(BlogPostBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# SEO Schemas
class SEOBase(BaseModel):
    page_path: str
    meta_title: Optional[str] = None
    meta_description: Optional[str] = None
    meta_keywords: Optional[str] = None
    og_title: Optional[str] = None
    og_description: Optional[str] = None
    og_image: Optional[str] = None


class SEOCreate(SEOBase):
    pass


class SEOUpdate(SEOBase):
    page_path: Optional[str] = None


class SEOSchema(SEOBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Rental Agreement Schemas
class RentalAgreementBase(BaseModel):
    title: str
    content: str
    is_active: bool = True


class RentalAgreementCreate(RentalAgreementBase):
    pass


class RentalAgreementUpdate(RentalAgreementBase):
    title: Optional[str] = None
    content: Optional[str] = None


class RentalAgreementSchema(RentalAgreementBase):
    id: int
    version: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Blog Post Routes
@router.get("/blog", response_model=List[BlogPostSchema])
def get_blog_posts(
    skip: int = 0,
    limit: int = 100,
    published_only: bool = True,
    db: Session = Depends(get_db)
):
    """Get blog posts"""
    query = db.query(BlogPost)
    if published_only:
        query = query.filter(BlogPost.is_published == True)
    posts = query.offset(skip).limit(limit).all()
    return posts


@router.post("/blog", response_model=BlogPostSchema, status_code=status.HTTP_201_CREATED)
def create_blog_post(
    post: BlogPostCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Create a blog post (admin only)"""
    db_post = BlogPost(**post.dict())
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post


@router.put("/blog/{post_id}", response_model=BlogPostSchema)
def update_blog_post(
    post_id: int,
    post: BlogPostUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Update a blog post (admin only)"""
    db_post = db.query(BlogPost).filter(BlogPost.id == post_id).first()
    if not db_post:
        raise HTTPException(status_code=404, detail="Blog post not found")
    
    update_data = post.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_post, field, value)
    
    db.commit()
    db.refresh(db_post)
    return db_post


# SEO Routes
@router.get("/seo", response_model=List[SEOSchema])
def get_seo_settings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Get all SEO settings (admin only)"""
    seo_settings = db.query(SEO).all()
    return seo_settings


@router.post("/seo", response_model=SEOSchema, status_code=status.HTTP_201_CREATED)
def create_seo_setting(
    seo: SEOCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Create SEO setting (admin only)"""
    db_seo = SEO(**seo.dict())
    db.add(db_seo)
    db.commit()
    db.refresh(db_seo)
    return db_seo


@router.put("/seo/{seo_id}", response_model=SEOSchema)
def update_seo_setting(
    seo_id: int,
    seo: SEOUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Update SEO setting (admin only)"""
    db_seo = db.query(SEO).filter(SEO.id == seo_id).first()
    if not db_seo:
        raise HTTPException(status_code=404, detail="SEO setting not found")
    
    update_data = seo.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_seo, field, value)
    
    db.commit()
    db.refresh(db_seo)
    return db_seo


# Rental Agreement Routes
@router.get("/rental-agreement", response_model=RentalAgreementSchema)
def get_rental_agreement(
    db: Session = Depends(get_db)
):
    """Get active rental agreement"""
    agreement = db.query(RentalAgreement).filter(RentalAgreement.is_active == True).first()
    if not agreement:
        raise HTTPException(status_code=404, detail="No active rental agreement found")
    return agreement


@router.post("/rental-agreement", response_model=RentalAgreementSchema, status_code=status.HTTP_201_CREATED)
def create_rental_agreement(
    agreement: RentalAgreementCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Create rental agreement (admin only)"""
    # Deactivate old agreements
    db.query(RentalAgreement).update({"is_active": False})
    
    # Get next version
    max_version = db.query(RentalAgreement).count() + 1
    
    db_agreement = RentalAgreement(**agreement.dict(), version=max_version)
    db.add(db_agreement)
    db.commit()
    db.refresh(db_agreement)
    return db_agreement


# Contact Routes
@router.get("/contacts", response_model=List[dict])
def get_contacts(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Get all contacts (admin only)"""
    contacts = db.query(Contact).offset(skip).limit(limit).all()
    return contacts

