"""
Rooms router — manage rooms, beds, and allot students to beds.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
import models
import schemas
import auth

router = APIRouter(prefix="/rooms", tags=["Rooms"])


def _bed_out(bed: models.Bed) -> schemas.BedOut:
    return schemas.BedOut(
        id=bed.id,
        label=bed.label,
        occupied=bed.occupied,
        student_name=bed.student.name if bed.student else None
    )


def _room_out(room: models.Room) -> schemas.RoomOut:
    return schemas.RoomOut(
        id=room.id,
        number=room.number,
        floor=room.floor,
        capacity=room.capacity,
        beds=[_bed_out(b) for b in room.beds]
    )


@router.get("", response_model=List[schemas.RoomOut])
def list_rooms(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    rooms = db.query(models.Room).order_by(models.Room.number).all()
    return [_room_out(r) for r in rooms]


@router.post("", response_model=schemas.RoomOut)
def create_room(
    payload: schemas.RoomCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role("admin"))
):
    existing = db.query(models.Room).filter(models.Room.number == payload.number).first()
    if existing:
        raise HTTPException(status_code=400, detail="Room number already exists")

    room = models.Room(number=payload.number, floor=payload.floor, capacity=payload.capacity)
    db.add(room)
    db.commit()
    db.refresh(room)

    # Auto-create beds A, B, C... based on capacity
    letters = "ABCDEFGH"
    for i in range(payload.capacity):
        bed = models.Bed(label=f"{payload.number}{letters[i]}", room_id=room.id)
        db.add(bed)
    db.commit()
    db.refresh(room)

    return _room_out(room)


@router.post("/allot")
def allot_bed(
    payload: schemas.AllotmentRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role("admin"))
):
    bed = db.query(models.Bed).filter(models.Bed.id == payload.bed_id).first()
    if not bed:
        raise HTTPException(status_code=404, detail="Bed not found")
    if bed.occupied:
        raise HTTPException(status_code=400, detail="This bed is already occupied")

    student = db.query(models.Student).filter(models.Student.id == payload.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    bed.occupied = True
    student.bed_id = bed.id
    db.commit()

    return {"message": f"{student.name} allotted to bed {bed.label} successfully"}


@router.post("/vacate/{bed_id}")
def vacate_bed(
    bed_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_role("admin"))
):
    bed = db.query(models.Bed).filter(models.Bed.id == bed_id).first()
    if not bed:
        raise HTTPException(status_code=404, detail="Bed not found")

    if bed.student:
        bed.student.bed_id = None

    bed.occupied = False
    db.commit()

    return {"message": f"Bed {bed.label} vacated successfully"}
