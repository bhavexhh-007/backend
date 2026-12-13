"""
Attendance router — Admin marks attendance; Student/Parent view it.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
import models
import schemas
import auth

router = APIRouter(prefix="/attendance", tags=["Attendance"])


@router.post("/mark", response_model=schemas.AttendanceOut)
def mark_attendance(
    payload: schemas.AttendanceMarkRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role("admin"))
):
    student = db.query(models.Student).filter(models.Student.id == payload.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    # One record per student per date — update if it already exists
    record = db.query(models.Attendance).filter(
        models.Attendance.student_id == payload.student_id,
        models.Attendance.date == payload.date
    ).first()

    if record:
        record.status = payload.status
    else:
        record = models.Attendance(
            student_id=payload.student_id,
            date=payload.date,
            status=payload.status
        )
        db.add(record)

    db.commit()
    db.refresh(record)
    return record


@router.get("/student/{student_id}", response_model=List[schemas.AttendanceOut])
def get_student_attendance(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    records = db.query(models.Attendance).filter(
        models.Attendance.student_id == student_id
    ).order_by(models.Attendance.date.desc()).all()
    return records


@router.get("/summary/{student_id}")
def get_attendance_summary(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    records = db.query(models.Attendance).filter(
        models.Attendance.student_id == student_id
    ).all()

    total = len(records)
    present = len([r for r in records if r.status == "Present"])
    absent = total - present
    percentage = round((present / total) * 100, 1) if total > 0 else 0

    return {
        "total_days": total,
        "present": present,
        "absent": absent,
        "percentage": percentage
    }
