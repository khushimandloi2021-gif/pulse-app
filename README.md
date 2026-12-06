# Pulse — Paid Audio-Call Assessment

Track: React Native (Expo) + Python (FastAPI)

## Seeded Accounts
- **Caller:** `+910000000001` (Starts at ₹0 balance)
- **Listener:** `Asha` (`listener_1`)

## Billing Choice
- ₹1 is debited immediately when the call starts (covering minute 1: 0–59s).
- Every ~15 seconds, the client sends a heartbeat to `POST /calls/:id/heartbeat`.
- Started minute is calculated as `(elapsed_seconds // 60) + 1`. Multiple heartbeats in the same minute do not double-charge.
- When balance reaches ₹0 and a new minute begins, the server auto-ends the call with no extra debit.

## How to Run Backend
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload