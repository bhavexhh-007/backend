"""
Students router — Admin manages student records.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
import models
import schemas
import auth

router = APIRouter(prefix="/students", tags=["Students"])


def _to_student_out(student: models.Student) -> schemas.StudentOut:
    bed_label = student.bed.label if student.bed else None
    room_number = student.bed.room.number if (student.bed and student.bed.room) else None
    return schemas.StudentOut(
        id=student.id,
        name=student.name,
        education=student.education,
        email=student.email,
        phone=student.phone,
        address=student.address,
        parent_name=student.parent_name,
        parent_phone=student.parent_phone,
        status=student.status,
        bed_label=bed_label,
        room_number=room_number,
    )


@router.get("", response_model=List[schemas.StudentOut])
def list_students(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role("admin"))
):
    students = db.query(models.Student).all()
    return [_to_student_out(s) for s in students]


@router.post("", response_model=schemas.StudentOut)
def create_student(
    payload: schemas.StudentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role("admin"))
):
    student = models.Student(**payload.dict())
    db.add(student)
    db.commit()
    db.refresh(student)

    # Every student gets an empty fee record so fee endpoints "just work"
    fee = models.Fee(student_id=student.id)
    db.add(fee)
    db.commit()

    return _to_student_out(student)


@router.get("/{student_id}", response_model=schemas.StudentOut)
def get_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return _to_student_out(student)


@router.put("/{student_id}", response_model=schemas.StudentOut)
def update_student(
    student_id: int,
    payload: schemas.StudentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role("admin"))
):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    for key, value in payload.dict().items():
        setattr(student, key, value)

    db.commit()
    db.refresh(student)
    return _to_student_out(student)


@router.delete("/{student_id}")
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role("admin"))
):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    db.delete(student)
    db.commit()
    return {"message": "Student deleted successfully"}
