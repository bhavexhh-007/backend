"""
Complaints router — Student raises complaints; Admin reviews and resolves them.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
import models
import schemas
import auth

router = APIRouter(prefix="/complaints", tags=["Complaints"])


def _complaint_out(c: models.Complaint) -> schemas.ComplaintOut:
    return schemas.ComplaintOut(
        id=c.id,
        category=c.category,
        description=c.description,
        status=c.status,
        created_at=c.created_at,
        student_name=c.student.name if c.student else None
    )


@router.post("", response_model=schemas.ComplaintOut)
def raise_complaint(
    payload: schemas.ComplaintCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role("student"))
):
    student = current_user.student
    if not student:
        raise HTTPException(status_code=400, detail="No student profile linked to this account")

    complaint = models.Complaint(
        student_id=student.id,
        category=payload.category,
        description=payload.description
    )
    db.add(complaint)
    db.commit()
    db.refresh(complaint)
    return _complaint_out(complaint)


@router.get("", response_model=List[schemas.ComplaintOut])
def list_all_complaints(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role("admin"))
):
    complaints = db.query(models.Complaint).order_by(models.Complaint.created_at.desc()).all()
    return [_complaint_out(c) for c in complaints]


@router.get("/student/{student_id}", response_model=List[schemas.ComplaintOut])
def list_student_complaints(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    complaints = db.query(models.Complaint).filter(
        models.Complaint.student_id == student_id
    ).order_by(models.Complaint.created_at.desc()).all()
    return [_complaint_out(c) for c in complaints]


@router.put("/{complaint_id}/status", response_model=schemas.ComplaintOut)
def update_complaint_status(
    complaint_id: int,
    payload: schemas.ComplaintStatusUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role("admin"))
):
    complaint = db.query(models.Complaint).filter(models.Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")

    complaint.status = payload.status
    db.commit()
    db.refresh(complaint)
    return _complaint_out(complaint)
