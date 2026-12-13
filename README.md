# Smart Hostel Management System — Backend

FastAPI backend for the SES Boys Hostel app (Admin / Student / Parent portals).

## Tech Stack

- **Python 3.10+**
- **FastAPI** — REST API framework
- **SQLAlchemy** — ORM
- **SQLite** — database (file: `hostel.db`, created automatically)
- **JWT (python-jose)** — authentication
- **Passlib (bcrypt)** — password hashing


## Setup (run this on your own laptop — needs internet for the first install)

```bash
# 1. Go into the backend folder
cd backend

# 2. (Recommended) Create a virtual environment
python -m venv venv

# Activate it:
#   Windows:
venv\Scripts\activate
#   Mac/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Seed the database with demo data (admin/student/parent accounts + sample rooms)
python seed.py

# 5. Run the server
uvicorn main:app --reload
```

The API will be running at: **http://127.0.0.1:8000**

## Demo it

Open **http://127.0.0.1:8000/docs** in your browser — this is FastAPI's
auto-generated interactive Swagger UI. You can test every single endpoint
(login, add student, mark attendance, approve leave, etc.) directly from
this page. This is the easiest way to demo the backend to your evaluators.

### Demo login credentials (created by `seed.py`)

| Role    | Email                        | Password    |
|---------|-------------------------------|-------------|
| Admin   | admin@ses.edu.in              | admin123    |
| Student | rahul.sharma@ses.edu.in       | student123  |
| Parent  | suresh.sharma@ses.edu.in      | parent123   |

### How to test in Swagger UI

1. Expand **POST /auth/login**, click "Try it out", enter one of the
   credentials above (with the matching `role`), click Execute.
2. Copy the `access_token` from the response.
3. Click the **Authorize** button (top-right, lock icon), paste the token,
   click Authorize.
4. Now you can try any other endpoint (e.g. `POST /leave/{leave_id}/approve`
   to see the bilingual message get generated).

## Project Structure

```
backend/
├── main.py              # FastAPI app + router registration
├── database.py          # SQLite connection setup
├── models.py             # SQLAlchemy tables
├── schemas.py             # Pydantic request/response models
├── auth.py                 # Password hashing + JWT
├── seed.py                  # Demo data seeder
├── requirements.txt
└── routers/
    ├── auth_router.py    # POST /auth/login
    ├── students.py       # Student CRUD (admin only)
    ├── rooms.py           # Rooms, beds, allotment
    ├── attendance.py      # Mark / view attendance
    ├── fees.py             # Fee structure + payments
    ├── complaints.py      # Raise / resolve complaints
    ├── notices.py          # Notice board
    └── leave.py             # Leave apply / approve / reject
                             # (bilingual message generated on approval)
```

## Connecting the frontend (WebView app)

The frontend currently uses hardcoded/mock data in each HTML page. To fully
connect it to this backend, each page's JavaScript needs to call these APIs
using `fetch()` instead of using static arrays, for example:

```javascript
const response = await fetch("http://127.0.0.1:8000/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password, role })
});
const data = await response.json();
// data.access_token, data.role, data.name, data.user_id
```

The login page (`index.html` / `script.js`) has already been updated to do
this — see it for a working example of calling the backend from the app.

For pages running inside an Android WebView pointed at a `file://` URL,
note that `http://127.0.0.1:8000` refers to the **phone itself**, not your
laptop. When testing on a real device/emulator, replace `127.0.0.1` with
your laptop's local network IP address (e.g. `192.168.1.5`), or use the
Android emulator's special alias `10.0.2.2` for the host machine.
