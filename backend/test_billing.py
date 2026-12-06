import time
from fastapi.testclient import TestClient
from main import app
from store import USERS, CALLS

client = TestClient(app)

def login_and_topup(amount):
    phone = "+910000000001"
    USERS[phone]["balance"] = 0  # Reset balance
    
    otp_res = client.post("/auth/otp/request", json={"phone": phone})
    otp_code = otp_res.json()["dev_otp"]
    
    verify_res = client.post("/auth/otp/verify", json={"phone": phone, "code": otp_code})
    token = verify_res.json()["token"]
    headers = {"Authorization": token}
    
    client.post("/wallet/topups", json={"amount": amount}, headers=headers)
    return headers

# Test 1: Same minute me double heartbeat -> sirf ₹1 charge hona chahiye
def test_double_heartbeat_same_minute():
    headers = login_and_topup(5)
    
    start_res = client.post("/calls", json={"listener_id": "listener_1"}, headers=headers)
    call_id = start_res.json()["call_id"]
    assert start_res.json()["remaining_balance"] == 4  # Minute 1 ka ₹1 kata
    
    # Same minute me 2 baar heartbeat bhejo
    hb1 = client.post(f"/calls/{call_id}/heartbeat", headers=headers)
    hb2 = client.post(f"/calls/{call_id}/heartbeat", headers=headers)
    
    assert hb1.json()["remaining_balance"] == 4
    assert hb2.json()["remaining_balance"] == 4  # Koi extra charge nahi

# Test 2: Zero balance hone par call auto-end ho aur extra debit na ho
def test_auto_end_at_zero_balance():
    headers = login_and_topup(1)  # Sirf ₹1 add kiya
    
    start_res = client.post("/calls", json={"listener_id": "listener_1"}, headers=headers)
    call_id = start_res.json()["call_id"]
    assert start_res.json()["remaining_balance"] == 0  # Minute 1 ka ₹1 kat gaya
    
    # Call ko 65 seconds purana simulate karo (Minute 2 start ho gaya)
    CALLS[call_id]["started_at"] = time.time() - 65
    
    hb = client.post(f"/calls/{call_id}/heartbeat", headers=headers)
    assert hb.json()["status"] == "ended"          # Call auto-end ho gayi
    assert hb.json()["remaining_balance"] == 0     # Balance negative nahi gaya