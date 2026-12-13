"""
Leave router — Student applies for leave; Admin approves/rejects.
On approval, a bilingual (English + Marathi) message is generated,
simulating the notification sent home to the parent.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
import models
import schemas
import auth

router = APIRouter(prefix="/leave", tags=["Leave"])


def _room_bed_label(student: models.Student) -> str:
    if student.bed:
        return student.bed.label
    return "Not Allotted"


def _leave_out(leave: models.LeaveRequest) -> schemas.LeaveOut:
    return schemas.LeaveOut(
        id=leave.id,
        leave_type=leave.leave_type,
        from_date=leave.from_date,
        to_date=leave.to_date,
        destination=leave.destination,
        reason=leave.reason,
        status=leave.status,
        applied_on=leave.applied_on,
        student_name=leave.student.name if leave.student else None,
        room_bed=_room_bed_label(leave.student) if leave.student else None,
        message_english=leave.message_english,
        message_marathi=leave.message_marathi,
    )


def build_bilingual_message(student_name: str, room_bed: str, leave_type: str,
                             from_date, to_date, reason: str, parent_name: str) -> tuple:
    """Builds the English and Marathi versions of the leave-approval message."""

    english = (
        f"Dear {parent_name or 'Parent'},\n\n"
        f"This is to inform you that your ward {student_name} (Room/Bed: {room_bed}) "
        f"has been granted {leave_type} leave from {from_date} to {to_date}.\n\n"
        f"Reason: {reason}\n\n"
        f"He is expected to return to the hostel on {to_date}.\n\n"
        f"Regards,\nSES Boys Hostel Administration"
    )

    marathi = (
        f"प्रिय {parent_name or 'पालक'},\n\n"
        f"आपला पाल्य {student_name} (खोली/बेड: {room_bed}) यांना {from_date} ते {to_date} "
        f"या कालावधीसाठी {leave_type} सुट्टी मंजूर करण्यात आली आहे.\n\n"
        f"कारण: {reason}\n\n"
        f"तो/ती {to_date} रोजी वसतिगृहात परत येणे अपेक्षित आहे.\n\n"
        f"धन्यवाद,\nएसईएस मुलांचे वसतिगृह प्रशासन"
    )

    return english, marathi


@router.post("", response_model=schemas.LeaveOut)
def apply_leave(
    payload: schemas.LeaveCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role("student"))
):
    student = current_user.student
    if not student:
        raise HTTPException(status_code=400, detail="No student profile linked to this account")

    if payload.to_date < payload.from_date:
        raise HTTPException(status_code=400, detail="'To Date' cannot be before 'From Date'")

    leave = models.LeaveRequest(
        student_id=student.id,
        leave_type=payload.leave_type,
        from_date=payload.from_date,
        to_date=payload.to_date,
        destination=payload.destination,
        reason=payload.reason
    )
    db.add(leave)
    db.commit()
    db.refresh(leave)
    return _leave_out(leave)


@router.get("", response_model=List[schemas.LeaveOut])
def list_all_leaves(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role("admin"))
):
    leaves = db.query(models.LeaveRequest).order_by(models.LeaveRequest.applied_on.desc()).all()
    return [_leave_out(l) for l in leaves]


@router.get("/student/{student_id}", response_model=List[schemas.LeaveOut])
def list_student_leaves(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    leaves = db.query(models.LeaveRequest).filter(
        models.LeaveRequest.student_id == student_id
    ).order_by(models.LeaveRequest.applied_on.desc()).all()
    return [_leave_out(l) for l in leaves]


@router.put("/{leave_id}/approve", response_model=schemas.LeaveDecisionResponse)
def approve_leave(
    leave_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role("admin"))
):
    leave = db.query(models.LeaveRequest).filter(models.LeaveRequest.id == leave_id).first()
    if not leave:
        raise HTTPException(status_code=404, detail="Leave request not found")

    student = leave.student

    english, marathi = build_bilingual_message(
        student_name=student.name,
        room_bed=_room_bed_label(student),
        leave_type=leave.leave_type,
        from_date=leave.from_date,
        to_date=leave.to_date,
        reason=leave.reason,
        parent_name=student.parent_name
    )

    leave.status = "Approved"
    leave.message_english = english
    leave.message_marathi = marathi

    db.commit()
    db.refresh(leave)

    return schemas.LeaveDecisionResponse(
        leave=_leave_out(leave),
        message_english=english,
        message_marathi=marathi
    )


@router.put("/{leave_id}/reject", response_model=schemas.LeaveOut)
def reject_leave(
    leave_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role("admin"))
):
    leave = db.query(models.LeaveRequest).filter(models.LeaveRequest.id == leave_id).first()
    if not leave:
        raise HTTPException(status_code=404, detail="Leave request not found")

    leave.status = "Rejected"
    db.commit()
    db.refresh(leave)
    return _leave_out(leave)
