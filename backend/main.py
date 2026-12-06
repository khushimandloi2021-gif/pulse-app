import time
import uuid
import random
from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from store import USERS, LISTENERS, OTPS, TOKENS, CALLS

app = FastAPI()

# Mobile app ko backend se connect karne ke liye CORS allow karna zaroori hai
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Request Models ---
class OtpRequest(BaseModel):
    phone: str

class OtpVerify(BaseModel):
    phone: str
    code: str

class TopUpRequest(BaseModel):
    amount: int

class StartCallRequest(BaseModel):
    listener_id: str

# --- Helper: Logged-in user check karne ke liye ---
def get_current_user(authorization: str = Header(None)):
    if not authorization or authorization not in TOKENS:
        raise HTTPException(status_code=401, detail="Invalid or missing token")
    phone = TOKENS[authorization]
    return USERS[phone]

# --- 1. OTP Login APIs ---
@app.post("/auth/otp/request")
def request_otp(req: OtpRequest):
    if req.phone not in USERS:
        USERS[req.phone] = {"phone": req.phone, "balance": 0}
    
    code = str(random.randint(1000, 9999))
    OTPS[req.phone] = {"code": code, "expires_at": time.time() + 300}  # 5 min expiry
    print(f"[MOCK SMS] OTP for {req.phone} is: {code}")
    
    # Dev-only field me OTP return kar rahe hain
    return {"message": "OTP sent", "dev_otp": code}

@app.post("/auth/otp/verify")
def verify_otp(req: OtpVerify):
    record = OTPS.get(req.phone)
    if not record or record["code"] != req.code or time.time() > record["expires_at"]:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")
    
    token = f"token-{uuid.uuid4().hex[:8]}"
    TOKENS[token] = req.phone
    return {"token": token, "phone": req.phone}

# --- 2. Wallet APIs ---
@app.get("/wallet")
def get_wallet(authorization: str = Header(None)):
    user = get_current_user(authorization)
    return {"balance": user["balance"]}

@app.post("/wallet/topups")
def topup_wallet(req: TopUpRequest, authorization: str = Header(None)):
    user = get_current_user(authorization)
    if req.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")
    user["balance"] += req.amount
    return {"balance": user["balance"]}

# --- 3. Call & Billing APIs ---
@app.post("/calls")
def start_call(req: StartCallRequest, authorization: str = Header(None)):
    user = get_current_user(authorization)
    if req.listener_id not in LISTENERS:
        raise HTTPException(status_code=404, detail="Listener not found")
    
    # Choice: Call start hote hi pehle minute ka ₹1 debit kar rahe hain
    if user["balance"] < 1:
        raise HTTPException(status_code=400, detail="Insufficient balance. Please top up.")
    
    user["balance"] -= 1
    call_id = f"call-{uuid.uuid4().hex[:6]}"
    CALLS[call_id] = {
        "id": call_id,
        "phone": user["phone"],
        "listener": LISTENERS[req.listener_id]["name"],
        "started_at": time.time(),
        "billed_minutes": 1,
        "status": "active"
    }
    return {
        "call_id": call_id,
        "listener": LISTENERS[req.listener_id]["name"],
        "status": "active",
        "elapsed_seconds": 0,
        "remaining_balance": user["balance"]
    }

@app.post("/calls/{call_id}/heartbeat")
def call_heartbeat(call_id: str, authorization: str = Header(None)):
    user = get_current_user(authorization)
    call = CALLS.get(call_id)
    if not call:
        raise HTTPException(status_code=404, detail="Call not found")
    
    elapsed = int(time.time() - call["started_at"])
    
    # Agar call pehle hi end ho chuki hai, toh kuch charge mat karo
    if call["status"] != "active":
        return {
            "status": "ended",
            "elapsed_seconds": elapsed,
            "remaining_balance": user["balance"]
        }
    
    # 0-59s = minute 1, 60-119s = minute 2 (61s = ₹2)
    current_minute = (elapsed // 60) + 1
    
    if current_minute > call["billed_minutes"]:
        minutes_to_bill = current_minute - call["billed_minutes"]
        if user["balance"] >= minutes_to_bill:
            user["balance"] -= minutes_to_bill
            call["billed_minutes"] = current_minute
        else:
            # Balance zero hai -> auto-end call, koi extra debit nahi
            call["status"] = "ended"
            
    return {
        "status": call["status"],
        "elapsed_seconds": elapsed,
        "remaining_balance": user["balance"]
    }

@app.post("/calls/{call_id}/end")
def end_call(call_id: str, authorization: str = Header(None)):
    user = get_current_user(authorization)
    call = CALLS.get(call_id)
    if not call:
        raise HTTPException(status_code=404, detail="Call not found")
    
    call["status"] = "ended"
    elapsed = int(time.time() - call["started_at"])
    return {
        "status": "ended",
        "elapsed_seconds": elapsed,
        "remaining_balance": user["balance"]
    }