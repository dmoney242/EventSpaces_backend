from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api import auth, venues, bookings, messages, cms

app = FastAPI(title="Venue Booking API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api")
app.include_router(venues.router, prefix="/api")
app.include_router(bookings.router, prefix="/api")
app.include_router(messages.router, prefix="/api")
app.include_router(cms.router, prefix="/api")


@app.get("/")
def read_root():
    return {"message": "Venue Booking API"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}

