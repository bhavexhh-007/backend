"""
Smart Hostel Management System — FastAPI Backend

Run:
    uvicorn main:app --reload

Swagger:
    http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy.orm import Session
from sqlalchemy import func, case

from database import engine, Base, get_db
import models

from models import Student, Room, Bed, Fee

import auth_router
import students
import rooms
import attendance
import fees
import complaints
import notices
import leave

# Create database tables
Base.metadata.create_all(bind=engine)


# FastAPI application
app = FastAPI(
    title="Smart Hostel Management System API",
    description="Backend API for SES Boys Hostel",
    version="1.0.0"
)

#cors 
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        "https://my-smart-hostel-system.netlify.app",
        "https://mysmarthostelsystem.netlify.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Routers
app.include_router(auth_router.router)
app.include_router(students.router)
app.include_router(rooms.router)
app.include_router(attendance.router)
app.include_router(fees.router)
app.include_router(complaints.router)
app.include_router(notices.router)
app.include_router(leave.router)


# Home API
@app.get("/")
def root():
    return {
        "message": "Smart Hostel Management System API is running",
        "docs": "/docs"
    }


# ==========================================
# ADMIN DASHBOARD STATISTICS API
# ==========================================

@app.get("/dashboard/stats")
def dashboard_stats(db: Session = Depends(get_db)):

    # Total Students
    total_students = (
        db.query(func.count(Student.id)).scalar() or 0
    )

    # Total Rooms
    total_rooms = (
        db.query(func.count(Room.id)).scalar() or 0
    )

    # Available Beds
    available_beds = (
        db.query(func.count(Bed.id))
        .filter(Bed.occupied.is_(False))
        .scalar() or 0
    )

    # Pending Fees
    total_fee = (
        Fee.hostel_fee +
        Fee.mess_fee +
        Fee.maintenance_fee
    )

    pending_fees = (
        db.query(
            func.coalesce(
                func.sum(
                    case(
                        (total_fee > Fee.paid_amount,
                         total_fee - Fee.paid_amount),
                        else_=0
                    )
                ),
                0
            )
        ).scalar()
    )

    return {
        "total_students": total_students,
        "total_rooms": total_rooms,
        "available_beds": available_beds,
        "pending_fees": round(float(pending_fees), 2)
    }
