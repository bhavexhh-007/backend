"""
Fees router — Admin sets fee structure and records payments;
Student/Parent view fee status and payment history.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
import models
import schemas
import auth

router = APIRouter(prefix="/fees", tags=["Fees"])


@router.post("/set", response_model=schemas.FeeOut)
def set_fee(
    payload: schemas.FeeSetRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role("admin"))
):
    fee = db.query(models.Fee).filter(models.Fee.student_id == payload.student_id).first()

    if not fee:
        fee = models.Fee(student_id=payload.student_id)
        db.add(fee)

    fee.hostel_fee = payload.hostel_fee
    fee.mess_fee = payload.mess_fee
    fee.maintenance_fee = payload.maintenance_fee
    fee.due_date = payload.due_date

    db.commit()
    db.refresh(fee)
    return fee


@router.get("/student/{student_id}", response_model=schemas.FeeOut)
def get_fee(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    fee = db.query(models.Fee).filter(models.Fee.student_id == student_id).first()
    if not fee:
        raise HTTPException(status_code=404, detail="Fee record not found for this student")
    return fee


@router.post("/{fee_id}/pay")
def record_payment(
    fee_id: int,
    payload: schemas.FeePaymentRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role("admin"))
):
    fee = db.query(models.Fee).filter(models.Fee.id == fee_id).first()
    if not fee:
        raise HTTPException(status_code=404, detail="Fee record not found")

    payment = models.FeePayment(fee_id=fee.id, amount=payload.amount, mode=payload.mode)
    fee.paid_amount += payload.amount

    db.add(payment)
    db.commit()

    return {"message": "Payment recorded successfully", "pending_amount": fee.pending_amount}


@router.get("/{fee_id}/payments")
def get_payment_history(
    fee_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    fee = db.query(models.Fee).filter(models.Fee.id == fee_id).first()
    if not fee:
        raise HTTPException(status_code=404, detail="Fee record not found")

    return [
        {
            "id": p.id,
            "amount": p.amount,
            "date": p.date,
            "mode": p.mode,
            "status": p.status
        }
        for p in fee.payments
    ]
