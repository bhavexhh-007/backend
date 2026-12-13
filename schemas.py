"""
Pydantic schemas — define the shape of data going in/out of the API.
"""

from pydantic import BaseModel, EmailStr
from datetime import date, datetime
from typing import Optional, List


# ---------- AUTH ----------

class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    role: str  # "admin" | "student" | "parent"


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    name: str
    user_id: int


# ---------- STUDENT ----------

class StudentBase(BaseModel):
    name: str
    education: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    parent_name: Optional[str] = None
    parent_phone: Optional[str] = None


class StudentCreate(StudentBase):
    pass


class StudentOut(StudentBase):
    id: int
    status: str
    bed_label: Optional[str] = None
    room_number: Optional[int] = None

    class Config:
        from_attributes = True


# ---------- ROOM / BED ----------

class BedOut(BaseModel):
    id: int
    label: str
    occupied: bool
    student_name: Optional[str] = None

    class Config:
        from_attributes = True


class RoomCreate(BaseModel):
    number: int
    floor: str
    capacity: int = 3


class RoomOut(BaseModel):
    id: int
    number: int
    floor: str
    capacity: int
    beds: List[BedOut] = []

    class Config:
        from_attributes = True


class AllotmentRequest(BaseModel):
    student_id: int
    bed_id: int


# ---------- ATTENDANCE ----------

class AttendanceMarkRequest(BaseModel):
    student_id: int
    date: date
    status: str  # "Present" | "Absent"


class AttendanceOut(BaseModel):
    id: int
    date: date
    status: str

    class Config:
        from_attributes = True


# ---------- FEES ----------

class FeeSetRequest(BaseModel):
    student_id: int
    hostel_fee: float = 0
    mess_fee: float = 0
    maintenance_fee: float = 0
    due_date: Optional[date] = None


class FeePaymentRequest(BaseModel):
    amount: float
    mode: str = "Cash"


class FeeOut(BaseModel):
    id: int
    hostel_fee: float
    mess_fee: float
    maintenance_fee: float
    paid_amount: float
    total_amount: float
    pending_amount: float
    due_date: Optional[date] = None

    class Config:
        from_attributes = True


# ---------- COMPLAINTS ----------

class ComplaintCreate(BaseModel):
    category: str
    description: str


class ComplaintStatusUpdate(BaseModel):
    status: str  # Pending | In Progress | Resolved


class ComplaintOut(BaseModel):
    id: int
    category: str
    description: str
    status: str
    created_at: datetime
    student_name: Optional[str] = None

    class Config:
        from_attributes = True


# ---------- NOTICES ----------

class NoticeCreate(BaseModel):
    title: str
    category: str
    priority: str = "normal"
    description: str


class NoticeOut(BaseModel):
    id: int
    title: str
    category: str
    priority: str
    description: str
    date: date

    class Config:
        from_attributes = True


# ---------- LEAVE ----------

class LeaveCreate(BaseModel):
    leave_type: str
    from_date: date
    to_date: date
    destination: Optional[str] = None
    reason: str


class LeaveOut(BaseModel):
    id: int
    leave_type: str
    from_date: date
    to_date: date
    destination: Optional[str] = None
    reason: str
    status: str
    applied_on: datetime
    student_name: Optional[str] = None
    room_bed: Optional[str] = None
    message_english: Optional[str] = None
    message_marathi: Optional[str] = None

    class Config:
        from_attributes = True


class LeaveDecisionResponse(BaseModel):
    leave: LeaveOut
    message_english: str
    message_marathi: str
