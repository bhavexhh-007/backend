"""
SQLAlchemy models — one class per database table.
"""

from sqlalchemy import (
    Column, Integer, String, Float, Boolean, Date, DateTime,
    ForeignKey, Text
)
from sqlalchemy.orm import relationship
from datetime import datetime

from database import Base


class User(Base):
    """Login account. Every Admin, Student, and Parent has one of these."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False)  # "admin" | "student" | "parent"

    # Only set when role == "student"
    # foreign_keys must be explicit here because there are TWO foreign key
    # paths between User and Student (Student.user_id, and User.ward_student_id
    # below) — without this, SQLAlchemy can't tell which one this relationship
    # should use and will raise an AmbiguousForeignKeysError at startup.
    student = relationship("Student", back_populates="user", foreign_keys="Student.user_id", uselist=False)

    # Only set when role == "parent" — points to their ward's Student row
    ward_student_id = Column(Integer, ForeignKey("students.id"), nullable=True)
    ward = relationship("Student", foreign_keys=[ward_student_id])


class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)
    number = Column(Integer, unique=True, nullable=False)
    floor = Column(String, nullable=False)
    capacity = Column(Integer, default=3)

    beds = relationship("Bed", back_populates="room", cascade="all, delete-orphan")


class Bed(Base):
    __tablename__ = "beds"

    id = Column(Integer, primary_key=True, index=True)
    label = Column(String, nullable=False)  # e.g. "204A"
    room_id = Column(Integer, ForeignKey("rooms.id"), nullable=False)
    occupied = Column(Boolean, default=False)

    room = relationship("Room", back_populates="beds")
    student = relationship("Student", back_populates="bed", uselist=False)


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=True)

    name = Column(String, nullable=False)
    education = Column(String, nullable=False)
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    address = Column(String, nullable=True)

    parent_name = Column(String, nullable=True)
    parent_phone = Column(String, nullable=True)

    bed_id = Column(Integer, ForeignKey("beds.id"), nullable=True)
    admission_date = Column(Date, default=datetime.utcnow)
    status = Column(String, default="Active")  # Active | Inactive

    user = relationship("User", back_populates="student", foreign_keys=[user_id])
    bed = relationship("Bed", back_populates="student")

    attendance_records = relationship("Attendance", back_populates="student", cascade="all, delete-orphan")
    fee = relationship("Fee", back_populates="student", uselist=False, cascade="all, delete-orphan")
    complaints = relationship("Complaint", back_populates="student", cascade="all, delete-orphan")
    leave_requests = relationship("LeaveRequest", back_populates="student", cascade="all, delete-orphan")


class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    date = Column(Date, nullable=False)
    status = Column(String, nullable=False)  # Present | Absent

    student = relationship("Student", back_populates="attendance_records")


class Fee(Base):
    __tablename__ = "fees"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), unique=True, nullable=False)

    hostel_fee = Column(Float, default=0)
    mess_fee = Column(Float, default=0)
    maintenance_fee = Column(Float, default=0)
    paid_amount = Column(Float, default=0)
    due_date = Column(Date, nullable=True)

    student = relationship("Student", back_populates="fee")
    payments = relationship("FeePayment", back_populates="fee", cascade="all, delete-orphan")

    @property
    def total_amount(self):
        return self.hostel_fee + self.mess_fee + self.maintenance_fee

    @property
    def pending_amount(self):
        return max(self.total_amount - self.paid_amount, 0)


class FeePayment(Base):
    __tablename__ = "fee_payments"

    id = Column(Integer, primary_key=True, index=True)
    fee_id = Column(Integer, ForeignKey("fees.id"), nullable=False)
    amount = Column(Float, nullable=False)
    date = Column(Date, default=datetime.utcnow)
    mode = Column(String, default="Cash")  # Cash | Online | Cheque
    status = Column(String, default="Success")

    fee = relationship("Fee", back_populates="payments")


class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    category = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    status = Column(String, default="Pending")  # Pending | In Progress | Resolved
    created_at = Column(DateTime, default=datetime.utcnow)

    student = relationship("Student", back_populates="complaints")


class Notice(Base):
    __tablename__ = "notices"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    category = Column(String, nullable=False)
    priority = Column(String, default="normal")  # normal | important
    description = Column(Text, nullable=False)
    date = Column(Date, default=datetime.utcnow)


class LeaveRequest(Base):
    __tablename__ = "leave_requests"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)

    leave_type = Column(String, nullable=False)  # Home Visit | Medical | Personal | Emergency | Other
    from_date = Column(Date, nullable=False)
    to_date = Column(Date, nullable=False)
    destination = Column(String, nullable=True)
    reason = Column(Text, nullable=False)

    status = Column(String, default="Pending")  # Pending | Approved | Rejected
    applied_on = Column(DateTime, default=datetime.utcnow)

    message_english = Column(Text, nullable=True)
    message_marathi = Column(Text, nullable=True)

    student = relationship("Student", back_populates="leave_requests")
