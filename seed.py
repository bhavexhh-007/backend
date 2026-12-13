"""
Smart Hostel Management - Demo Data Seeder
Safe to re-run. Existing records are preserved.
"""

from datetime import date, datetime, timedelta

from database import SessionLocal, engine, Base
import models
import auth

Base.metadata.create_all(bind=engine)

db = SessionLocal()


def get_or_create_user(name, email, password, role, ward_student_id=None):
    user = db.query(models.User).filter(
        models.User.email == email
    ).first()

    if user:
        return user

    user = models.User(
        name=name,
        email=email,
        password_hash=auth.hash_password(password),
        role=role,
        ward_student_id=ward_student_id
    )

    db.add(user)
    db.flush()

    return user


def get_or_create_student(name, email, phone, parent_name,
                          parent_phone, address):

    student = db.query(models.Student).filter(
        models.Student.email == email
    ).first()

    if student:
        return student

    student = models.Student(
        name=name,
        education="B.Tech 2nd Year",
        email=email,
        phone=phone,
        address=address,
        parent_name=parent_name,
        parent_phone=parent_phone,
        admission_date=date(2026, 6, 15),
        status="Active"
    )

    db.add(student)
    db.flush()

    return student


def seed():

    print("\nStarting Smart Hostel Demo Data Seeding...")

    # ------------------------------------------------
    # 1. ADMIN
    # ------------------------------------------------

    get_or_create_user(
        "Admin",
        "admin@ses.edu.in",
        "admin123",
        "admin"
    )

    print("Admin checked.")

    # ------------------------------------------------
    # 2. ROOMS - TARGET 10 ROOMS
    # ------------------------------------------------

    room_data = [
        (101, "Ground Floor"),
        (102, "Ground Floor"),
        (103, "Ground Floor"),
        (104, "Ground Floor"),
        (105, "Ground Floor"),
        (106, "Ground Floor"),
        (201, "1st Floor"),
        (202, "1st Floor"),
        (203, "1st Floor"),
        (204, "1st Floor"),
    ]

    for number, floor in room_data:

        room = db.query(models.Room).filter(
            models.Room.number == number
        ).first()

        if not room:
            room = models.Room(
                number=number,
                floor=floor,
                capacity=3
            )
            db.add(room)
            db.flush()

    db.flush()

    # ------------------------------------------------
    # 3. BEDS - TARGET 30 BEDS
    # ------------------------------------------------

    rooms = db.query(models.Room).order_by(
        models.Room.number
    ).all()

    for room in rooms:

        for letter in "ABC":

            label = f"{room.number}{letter}"

            bed = db.query(models.Bed).filter(
                models.Bed.label == label
            ).first()

            if not bed:
                db.add(
                    models.Bed(
                        label=label,
                        room_id=room.id,
                        occupied=False
                    )
                )

    db.flush()

    print("Rooms and beds checked.")

    # ------------------------------------------------
    # 4. STUDENTS
    # ------------------------------------------------

    student_data = [

        ("Amit Verma", "amit.verma@ses.edu.in",
         "9876500001", "Rajesh Verma", "9876501001"),

        ("Priya Patel", "priya.patel@ses.edu.in",
         "9876500002", "Mahesh Patel", "9876501002"),

        ("Rohan Deshmukh", "rohan.d@ses.edu.in",
         "9876500003", "Sanjay Deshmukh", "9876501003"),

        ("Sneha Joshi", "sneha.j@ses.edu.in",
         "9876500004", "Anil Joshi", "9876501004"),

        ("Akash More", "akash.more@ses.edu.in",
         "9876500005", "Vijay More", "9876501005"),

        ("Pooja Sharma", "pooja.s@ses.edu.in",
         "9876500006", "Ramesh Sharma", "9876501006"),

        ("Kunal Patil", "kunal.p@ses.edu.in",
         "9876500007", "Prakash Patil", "9876501007"),

        ("Neha Kulkarni", "neha.k@ses.edu.in",
         "9876500008", "Suresh Kulkarni", "9876501008"),

        ("Ritesh Pawar", "ritesh.p@ses.edu.in",
         "9876500009", "Ganesh Pawar", "9876501009"),

        ("Anjali Singh", "anjali.s@ses.edu.in",
         "9876500010", "Rakesh Singh", "9876501010"),

        ("Vikas Chavan", "vikas.c@ses.edu.in",
         "9876500011", "Ram Chavan", "9876501011"),

        ("Komal Jadhav", "komal.j@ses.edu.in",
         "9876500012", "Dinesh Jadhav", "9876501012"),

        ("Sahil Khan", "sahil.k@ses.edu.in",
         "9876500013", "Imran Khan", "9876501013"),

    ]

    for name, email, phone, parent, parent_phone in student_data:

        get_or_create_student(
            name,
            email,
            phone,
            parent,
            parent_phone,
            "Shirpur, Maharashtra"
        )

    students = db.query(models.Student).order_by(
        models.Student.id
    ).all()

    print("Students:", len(students))

    # ------------------------------------------------
    # 5. BED ALLOCATION
    # ------------------------------------------------

    for student in students:

        if student.bed_id is None:

            free_beds = db.query(models.Bed).filter(
                models.Bed.occupied == False
            ).order_by(models.Bed.id).all()

            for bed in free_beds:

                already_assigned = db.query(
                    models.Student
                ).filter(
                    models.Student.bed_id == bed.id
                ).first()

                if not already_assigned:

                    student.bed_id = bed.id
                    bed.occupied = True
                    break

    db.flush()

    # ------------------------------------------------
    # 6. FEES AND PAYMENT HISTORY
    # ------------------------------------------------

    for index, student in enumerate(students):

        fee = db.query(models.Fee).filter(
            models.Fee.student_id == student.id
        ).first()

        if not fee:

            total_hostel = 25000
            total_mess = 18000
            maintenance = 2000

            paid = [20000, 15000, 25000, 10000, 30000][index % 5]

            fee = models.Fee(
                student_id=student.id,
                hostel_fee=total_hostel,
                mess_fee=total_mess,
                maintenance_fee=maintenance,
                paid_amount=paid,
                due_date=date(2027, 1, 15)
            )

            db.add(fee)
            db.flush()

        # Create payment history if no payment exists
        if fee.paid_amount > 0 and not fee.payments:

            db.add(
                models.FeePayment(
                    fee_id=fee.id,
                    amount=fee.paid_amount,
                    date=date.today(),
                    mode="Online",
                    status="Success"
                )
            )

    print("Fees and payment history checked.")

    # ------------------------------------------------
    # 7. ATTENDANCE - 7 DAYS
    # ------------------------------------------------

    for student_index, student in enumerate(students):

        for day in range(7):

            attendance_date = date.today() - timedelta(days=day)

            existing = db.query(
                models.Attendance
            ).filter(
                models.Attendance.student_id == student.id,
                models.Attendance.date == attendance_date
            ).first()

            if not existing:

                status = (
                    "Absent"
                    if (student_index + day) % 7 == 0
                    else "Present"
                )

                db.add(
                    models.Attendance(
                        student_id=student.id,
                        date=attendance_date,
                        status=status
                    )
                )

    print("Attendance checked.")

    # ------------------------------------------------
    # 8. COMPLAINTS - 6
    # ------------------------------------------------

    complaints_data = [
        (0, "Electricity", "Room light is not working.", "Pending"),
        (1, "Water", "Water supply issue in bathroom.", "In Progress"),
        (2, "Cleaning", "Room cleaning required.", "Resolved"),
        (3, "Internet", "WiFi connection is slow.", "Pending"),
        (4, "Maintenance", "Fan needs maintenance.", "In Progress"),
        (5, "Mess", "Food quality improvement requested.", "Pending"),
    ]

    for index, category, description, status in complaints_data:

        student = students[index]

        existing = db.query(models.Complaint).filter(
            models.Complaint.student_id == student.id,
            models.Complaint.description == description
        ).first()

        if not existing:

            db.add(
                models.Complaint(
                    student_id=student.id,
                    category=category,
                    description=description,
                    status=status,
                    created_at=datetime.now() - timedelta(days=index)
                )
            )

    print("Complaints checked.")

    # ------------------------------------------------
    # 9. NOTICES - 5
    # ------------------------------------------------

    notices_data = [

        (
            "Hostel Meeting",
            "General",
            "important",
            "All students must attend the hostel meeting."
        ),

        (
            "Mess Timing Update",
            "Mess",
            "normal",
            "Updated mess timings will be followed from Monday."
        ),

        (
            "Cleanliness Drive",
            "General",
            "normal",
            "All students are requested to maintain cleanliness."
        ),

        (
            "Fee Payment Reminder",
            "Fees",
            "important",
            "Students should complete their pending hostel fees."
        ),

        (
            "Sports Competition",
            "Events",
            "normal",
            "Hostel sports competition registrations are open."
        ),

    ]

    for title, category, priority, description in notices_data:

        existing = db.query(models.Notice).filter(
            models.Notice.title == title
        ).first()

        if not existing:

            db.add(
                models.Notice(
                    title=title,
                    category=category,
                    priority=priority,
                    description=description,
                    date=date.today()
                )
            )

    print("Notices checked.")

    # ------------------------------------------------
    # 10. LEAVE REQUESTS - 5
    # ------------------------------------------------

    leave_data = [

        (0, "Home Visit", "Dhule", "Visiting family for the weekend."),
        (1, "Medical", "Shirpur Hospital", "Medical checkup."),
        (2, "Personal", "Jalgaon", "Personal family work."),
        (3, "Emergency", "Nashik", "Family emergency."),
        (4, "Home Visit", "Nandurbar", "Going home for a family function."),

    ]

    for index, leave_type, destination, reason in leave_data:

        student = students[index]

        from_date = date.today() + timedelta(days=index + 1)
        to_date = from_date + timedelta(days=2)

        existing = db.query(models.LeaveRequest).filter(
            models.LeaveRequest.student_id == student.id,
            models.LeaveRequest.reason == reason
        ).first()

        if not existing:

            db.add(
                models.LeaveRequest(
                    student_id=student.id,
                    leave_type=leave_type,
                    from_date=from_date,
                    to_date=to_date,
                    destination=destination,
                    reason=reason,
                    status="Pending"
                )
            )

    print("Leave requests checked.")

    # ------------------------------------------------
    # FINAL COMMIT
    # ------------------------------------------------

    db.commit()

    print("\n====================================")
    print("SMART HOSTEL DEMO DATA READY!")
    print("====================================")

    print("Users:", db.query(models.User).count())
    print("Students:", db.query(models.Student).count())
    print("Rooms:", db.query(models.Room).count())
    print("Beds:", db.query(models.Bed).count())
    print("Attendance:", db.query(models.Attendance).count())
    print("Fees:", db.query(models.Fee).count())
    print("Payments:", db.query(models.FeePayment).count())
    print("Complaints:", db.query(models.Complaint).count())
    print("Notices:", db.query(models.Notice).count())
    print("Leave Requests:", db.query(models.LeaveRequest).count())

    print("\nDemo data seeding completed successfully!")


if __name__ == "__main__":

    try:
        seed()

    except Exception as e:
        db.rollback()
        print("\nERROR:", e)
        raise

    finally:
        db.close()