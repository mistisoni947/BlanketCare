
from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field, EmailStr
from pwdlib import PasswordHash
from fastapi.middleware.cors import CORSMiddleware
import os
import sqlite3

from dotenv import load_dotenv
from database import get_db_connection
from models import create_tables

load_dotenv()

app = FastAPI(title="Blanket Donation Platform")

# AUTHENTICATION SETTINGS
SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:
    raise ValueError("SECRET_KEY is missing from .env file")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

password_hash = PasswordHash.recommended()
security = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = payload.get("sub")
        role = payload.get("role")

        if user_id is None or role not in ["donor", "ngo"]:
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication"
            )

        return {
            "user_id": int(user_id),
            "role": role
        }

    except (JWTError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

def hash_password(password: str) -> str:
    return password_hash.hash(password)

def verify_password(password: str, hashed_password: str) -> bool:
    return password_hash.verify(password, hashed_password)

def create_access_token(data: dict) -> str:
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({"exp": expire})

    return jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

# CORS CONFIGURATION
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://blanket-care.vercel.app"
],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

@app.on_event("startup")
def startup():
    create_tables()

# DONOR REGISTRATION
class Donor(BaseModel):
    name: str = Field(min_length=2)
    email: EmailStr
    phone: str = Field(
        min_length=10,
        max_length=10,
        pattern=r"^[0-9]{10}$"
    )
    password: str = Field(min_length=8)

@app.post("/donors")
def register_donor(donor: Donor):
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        hashed = hash_password(donor.password)

        cursor.execute(
            """
            INSERT INTO donors (name, email, phone, password_hash)
            VALUES (?, ?, ?, ?)
            """,
            (
                donor.name,
                str(donor.email),
                donor.phone,
                hashed
            )
        )

        conn.commit()

        return {
            "message": "Donor registered successfully!",
            "donor_id": cursor.lastrowid
        }

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    finally:
        conn.close()

# NGO REGISTRATION
class NGO(BaseModel):
    name: str = Field(min_length=2)
    email: EmailStr
    location: str = Field(min_length=3)
    phone: str = Field(
        min_length=10,
        max_length=10,
        pattern=r"^[0-9]{10}$"
    )
    password: str = Field(min_length=8)

@app.post("/ngos")
def register_ngo(ngo: NGO):
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        hashed = hash_password(ngo.password)

        cursor.execute(
            """
            INSERT INTO ngos (name, email, location, phone, password_hash)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
             ngo.name,
             str(ngo.email),
             ngo.location,
             ngo.phone,
             hashed
)
        )

        conn.commit()

        return {
            "message": "NGO registered successfully!",
            "ngo_id": cursor.lastrowid
        }

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    finally:
        conn.close()

# LOGIN MODEL
class LoginData(BaseModel):
    email: str
    password: str

# DONOR LOGIN
@app.post("/donor-login")
def donor_login(login: LoginData):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, password_hash FROM donors WHERE email = ?",
        (login.email,)
    )

    donor = cursor.fetchone()
    conn.close()

    if donor is None or not donor["password_hash"]:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not verify_password(login.password, donor["password_hash"]):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = create_access_token({
        "sub": str(donor["id"]),
        "role": "donor"
    })

    return {
        "message": "Donor login successful!",
        "user_id": donor["id"],
        "access_token": token,
        "token_type": "bearer"
    }

# NGO LOGIN
@app.post("/ngo-login")
def ngo_login(login: LoginData):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, password_hash FROM ngos WHERE email = ?",
        (login.email,)
    )

    ngo = cursor.fetchone()
    conn.close()

    if ngo is None or not ngo["password_hash"]:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not verify_password(login.password, ngo["password_hash"]):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = create_access_token({
        "sub": str(ngo["id"]),
        "role": "ngo"
    })

    return {
        "message": "NGO login successful!",
        "user_id": ngo["id"],
        "access_token": token,
        "token_type": "bearer"
    }

# ADD DONATION
class Donation(BaseModel):
    donor_id: int = Field(gt=0)
    blanket_quantity: int = Field(gt=0)

@app.post("/donations")
def add_donation(
    donation: Donation,
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "donor":
        raise HTTPException(
            status_code=403,
            detail="Only donors can add donations"
        )

    if current_user["user_id"] != donation.donor_id:
        raise HTTPException(
            status_code=403,
            detail="You can only donate from your own account"
        )

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id FROM donors WHERE id = ?",
        (donation.donor_id,)
    )

    donor = cursor.fetchone()

    if donor is None:
        conn.close()
        raise HTTPException(
            status_code=404,
            detail="Donor not found"
        )

    cursor.execute(
        """
        INSERT INTO donations (donor_id, blanket_quantity)
        VALUES (?, ?)
        """,
        (donation.donor_id, donation.blanket_quantity)
    )

    conn.commit()
    donation_id = cursor.lastrowid
    conn.close()

    return {
        "message": "Donation added successfully!",
        "donation_id": donation_id
    }

# VIEW DONATIONS
@app.get("/donations")
def get_donations(
    current_user: dict = Depends(get_current_user)
):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            donations.id,
            donors.name AS donor_name,
            donations.blanket_quantity,
            donations.status
        FROM donations
        JOIN donors ON donations.donor_id = donors.id
    """)

    donations = cursor.fetchall()
    conn.close()

    return [dict(donation) for donation in donations]

# MY DONATIONS
@app.get("/my-donations")
def get_my_donations(
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "donor":
        raise HTTPException(
            status_code=403,
            detail="Only donors can view their donations"
        )

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            blanket_quantity,
            status
        FROM donations
        WHERE donor_id = ?
        ORDER BY id DESC
    """, (current_user["user_id"],))

    donations = cursor.fetchall()
    conn.close()

    return [dict(item) for item in donations]

# CREATE NGO REQUEST
class DonationRequest(BaseModel):
    ngo_id: int = Field(gt=0)
    blanket_quantity: int = Field(gt=0)

@app.post("/requests")
def create_donation_request(
    request: DonationRequest,
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "ngo":
        raise HTTPException(
            status_code=403,
            detail="Only NGOs can create requests"
        )

    if current_user["user_id"] != request.ngo_id:
        raise HTTPException(
            status_code=403,
            detail="You can only request from your own NGO account"
        )

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id FROM ngos WHERE id = ?",
        (request.ngo_id,)
    )

    ngo = cursor.fetchone()

    if ngo is None:
        conn.close()
        raise HTTPException(
            status_code=404,
            detail="NGO not found"
        )

    cursor.execute(
        """
        INSERT INTO donation_requests (ngo_id, blanket_quantity)
        VALUES (?, ?)
        """,
        (request.ngo_id, request.blanket_quantity)
    )

    conn.commit()
    request_id = cursor.lastrowid
    conn.close()

    return {
        "message": "Donation request created successfully!",
        "request_id": request_id
    }

# VIEW REQUESTS
@app.get("/requests")
def get_donation_requests(
    current_user: dict = Depends(get_current_user)
):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            donation_requests.id,
            ngos.name AS ngo_name,
            ngos.location,
            ngos.phone AS ngo_phone,
            donation_requests.blanket_quantity,
            donation_requests.status
        FROM donation_requests
        JOIN ngos ON donation_requests.ngo_id = ngos.id
    """)

    requests = cursor.fetchall()
    conn.close()

    return [dict(request) for request in requests]

# MY REQUESTS
@app.get("/my-requests")
def get_my_requests(
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "ngo":
        raise HTTPException(
            status_code=403,
            detail="Only NGOs can view their requests"
        )

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            blanket_quantity,
            status
        FROM donation_requests
        WHERE ngo_id = ?
        ORDER BY id DESC
    """, (current_user["user_id"],))

    requests = cursor.fetchall()
    conn.close()

    return [dict(item) for item in requests]

# UPDATE DONATION STATUS
@app.put("/donations/{donation_id}/status")
def update_donation_status(
    donation_id: int,
    status: str,
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "donor":
        raise HTTPException(
            status_code=403,
            detail="Only donors can update donation status"
        )

    if status != "Available":
        raise HTTPException(
            status_code=400,
            detail="Donation status is updated automatically after allocation"
        )

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT blanket_quantity
        FROM donations
        WHERE id = ? AND donor_id = ?
    """, (donation_id, current_user["user_id"]))

    donation = cursor.fetchone()

    if donation is None:
        conn.close()
        raise HTTPException(
            status_code=404,
            detail="Donation not found or does not belong to you"
        )

    cursor.execute("""
        SELECT COALESCE(SUM(blanket_quantity), 0)
        FROM donation_allocations
        WHERE donation_id = ?
    """, (donation_id,))

    allocated = cursor.fetchone()[0]

    if allocated >= donation["blanket_quantity"]:
        conn.close()
        raise HTTPException(
            status_code=400,
            detail="Fully allocated donation cannot be marked Available"
        )

    cursor.execute("""
        UPDATE donations
        SET status = 'Available'
        WHERE id = ?
    """, (donation_id,))

    conn.commit()
    conn.close()

    return {
        "message": "Donation status updated successfully!"
    }

# UPDATE REQUEST STATUS
@app.put("/requests/{request_id}/status")
def update_request_status(
    request_id: int,
    status: str,
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "ngo":
        raise HTTPException(
            status_code=403,
            detail="Only NGOs can update request status"
        )

    if status not in ["Pending", "Approved"]:
        raise HTTPException(
            status_code=400,
            detail="Completed status is updated automatically after full allocation"
        )

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT blanket_quantity
        FROM donation_requests
        WHERE id = ? AND ngo_id = ?
    """, (request_id, current_user["user_id"]))

    request = cursor.fetchone()

    if request is None:
        conn.close()
        raise HTTPException(
            status_code=404,
            detail="Request not found or does not belong to you"
        )

    cursor.execute("""
        SELECT COALESCE(SUM(blanket_quantity), 0)
        FROM donation_allocations
        WHERE request_id = ?
    """, (request_id,))

    allocated = cursor.fetchone()[0]

    if allocated >= request["blanket_quantity"]:
        conn.close()
        raise HTTPException(
            status_code=400,
            detail="Fully allocated request cannot be changed"
        )

    cursor.execute("""
        UPDATE donation_requests
        SET status = ?
        WHERE id = ?
    """, (status, request_id))

    conn.commit()
    conn.close()

    return {
        "message": "Request status updated successfully!"
    }

# VIEW NGOS
@app.get("/ngos")
def get_ngos():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, name, email, location FROM ngos"
    )

    ngos = cursor.fetchall()
    conn.close()

    return [dict(ngo) for ngo in ngos]

# VIEW DONORS
@app.get("/donors")
def get_donors():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, name, email, phone FROM donors"
    )

    donors = cursor.fetchall()
    conn.close()

    return [dict(donor) for donor in donors]

# DONATION SUMMARY
@app.get("/summary")
def get_summary():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            COUNT(*) AS total_donations,
            COALESCE(SUM(blanket_quantity), 0) AS total_blankets
        FROM donations
    """)

    summary = cursor.fetchone()
    conn.close()

    return dict(summary)

# AVAILABLE BLANKETS
@app.get("/available-blankets")
def get_available_blankets():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COALESCE(
            SUM(
                donations.blanket_quantity -
                COALESCE((
                    SELECT SUM(blanket_quantity)
                    FROM donation_allocations
                    WHERE donation_id = donations.id
                ), 0)
            ),
            0
        ) AS available_blankets
        FROM donations
    """)

    result = cursor.fetchone()
    conn.close()

    return dict(result)

# REQUEST SUMMARY
@app.get("/request-summary")
def get_request_summary():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            COUNT(*) AS total_requests,
            COALESCE(SUM(blanket_quantity), 0) AS total_requested_blankets
        FROM donation_requests
    """)

    result = cursor.fetchone()
    conn.close()

    return dict(result)

# AVAILABLE DONATIONS
@app.get("/available-donations")
def get_available_donations():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            donations.id,
            donors.name AS donor_name,
            donations.blanket_quantity,
            donations.blanket_quantity -
            COALESCE((
                SELECT SUM(blanket_quantity)
                FROM donation_allocations
                WHERE donation_id = donations.id
            ), 0) AS remaining_quantity,
            donations.status
        FROM donations
        JOIN donors ON donations.donor_id = donors.id
        WHERE donations.blanket_quantity -
            COALESCE((
                SELECT SUM(blanket_quantity)
                FROM donation_allocations
                WHERE donation_id = donations.id
            ), 0) > 0
    """)

    donations = cursor.fetchall()
    conn.close()

    return [dict(donation) for donation in donations]

# ALLOCATION MODEL
class Allocation(BaseModel):
    donation_id: int = Field(gt=0)
    request_id: int = Field(gt=0)
    blanket_quantity: int = Field(gt=0)

# ALLOCATE BLANKETS
@app.post("/allocations")
def allocate_blankets(
    allocation: Allocation,
    current_user: dict = Depends(get_current_user)
):
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        quantity = allocation.blanket_quantity

        if current_user["role"] != "donor":
            raise HTTPException(
                status_code=403,
                detail="Only donors can allocate blankets"
            )

        cursor.execute("""
            SELECT blanket_quantity
            FROM donations
            WHERE id = ? AND donor_id = ?
        """, (
            allocation.donation_id,
            current_user["user_id"]
        ))

        donation = cursor.fetchone()

        if donation is None:
            raise HTTPException(
                status_code=404,
                detail="Donation not found or does not belong to you"
            )

        cursor.execute("""
            SELECT blanket_quantity
            FROM donation_requests
            WHERE id = ?
        """, (allocation.request_id,))

        request = cursor.fetchone()

        if request is None:
            raise HTTPException(
                status_code=404,
                detail="Request not found"
            )

        cursor.execute("""
            SELECT COALESCE(SUM(blanket_quantity), 0)
            FROM donation_allocations
            WHERE donation_id = ?
        """, (allocation.donation_id,))

        allocated_donations = cursor.fetchone()[0]

        donation_remaining = (
            donation["blanket_quantity"] - allocated_donations
        )

        cursor.execute("""
            SELECT COALESCE(SUM(blanket_quantity), 0)
            FROM donation_allocations
            WHERE request_id = ?
        """, (allocation.request_id,))

        allocated_requests = cursor.fetchone()[0]

        request_remaining = (
            request["blanket_quantity"] - allocated_requests
        )

        if donation_remaining <= 0:
            raise HTTPException(
                status_code=400,
                detail="Donation is already fully allocated"
            )

        if request_remaining <= 0:
            raise HTTPException(
                status_code=400,
                detail="NGO request is already completed"
            )

        if quantity > donation_remaining:
            raise HTTPException(
                status_code=400,
                detail="Not enough available blankets"
            )

        if quantity > request_remaining:
            raise HTTPException(
                status_code=400,
                detail="Quantity exceeds NGO request"
            )

        cursor.execute("""
            INSERT INTO donation_allocations
            (donation_id, request_id, blanket_quantity)
            VALUES (?, ?, ?)
        """, (
            allocation.donation_id,
            allocation.request_id,
            quantity
        ))

        allocation_id = cursor.lastrowid

        new_donation_remaining = donation_remaining - quantity
        new_request_remaining = request_remaining - quantity

        if new_donation_remaining == 0:
            cursor.execute("""
                UPDATE donations
                SET status = 'Distributed'
                WHERE id = ?
            """, (allocation.donation_id,))

        if new_request_remaining == 0:
            cursor.execute("""
                UPDATE donation_requests
                SET status = 'Completed'
                WHERE id = ?
            """, (allocation.request_id,))
        else:
            cursor.execute("""
                UPDATE donation_requests
                SET status = 'Approved'
                WHERE id = ?
            """, (allocation.request_id,))

        conn.commit()

        return {
            "message": "Blankets allocated successfully!",
            "allocation_id": allocation_id,
            "allocated_quantity": quantity,
            "donation_remaining": new_donation_remaining,
            "request_remaining": new_request_remaining
        }

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()

# VIEW ALLOCATION HISTORY
@app.get("/allocations")
def get_allocations(
    current_user: dict = Depends(get_current_user)
):
    conn = get_db_connection()
    cursor = conn.cursor()

    if current_user["role"] == "donor":
        cursor.execute("""
            SELECT
                donation_allocations.id,
                donors.name AS donor_name,
                ngos.name AS ngo_name,
                donation_allocations.blanket_quantity,
                donation_allocations.distribution_status
            FROM donation_allocations
            JOIN donations
                ON donation_allocations.donation_id = donations.id
            JOIN donors
                ON donations.donor_id = donors.id
            JOIN donation_requests
                ON donation_allocations.request_id = donation_requests.id
            JOIN ngos
                ON donation_requests.ngo_id = ngos.id
            WHERE donations.donor_id = ?
        """, (current_user["user_id"],))

    else:
        cursor.execute("""
            SELECT
                donation_allocations.id,
                donors.name AS donor_name,
                ngos.name AS ngo_name,
                donation_allocations.blanket_quantity,
                donation_allocations.distribution_status
            FROM donation_allocations
            JOIN donations
                ON donation_allocations.donation_id = donations.id
            JOIN donors
                ON donations.donor_id = donors.id
            JOIN donation_requests
                ON donation_allocations.request_id = donation_requests.id
            JOIN ngos
                ON donation_requests.ngo_id = ngos.id
            WHERE donation_requests.ngo_id = ?
        """, (current_user["user_id"],))

    allocations = cursor.fetchall()
    conn.close()

    return [dict(item) for item in allocations]

# REMAINING BLANKETS
@app.get("/remaining-blankets")
def get_remaining_blankets():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            COALESCE(SUM(d.blanket_quantity), 0)
            -
            COALESCE(SUM(a.allocated_quantity), 0)
            AS remaining_blankets
        FROM donations d
        LEFT JOIN (
            SELECT
                donation_id,
                SUM(blanket_quantity) AS allocated_quantity
            FROM donation_allocations
            GROUP BY donation_id
        ) a ON d.id = a.donation_id
    """)

    result = cursor.fetchone()
    conn.close()

    return dict(result)

# HOME
@app.get("/")
def home():
    return {
        "message": "Blanket Donation Backend is Running!"
    }