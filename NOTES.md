#### 9. `NOTES.md`
```markdown
# Engineering Notes

## Key Design Decisions
1. **Server as Source of Truth:** All elapsed time and balance deductions are calculated on the FastAPI backend using `started_at` timestamps. The mobile app only renders values returned by the server.
2. **Idempotent Per-Minute Billing:** Tracking `billed_minutes` per call ensures that multiple 15-second heartbeats inside the same minute never double-charge the caller.
3. **Debit First Minute on Connect:** Charging ₹1 on `POST /calls` guarantees a caller with ₹0 balance cannot initiate a call.
4. **Double-Tap Protection:** The mobile client disables the "Call Asha" button using an `isStarting` state flag until the API responds.
5. **In-Memory Store:** Used Python dictionaries (`store.py`) to keep the system compact and easy to test without external DB setup.

## One Thing AI Got Wrong That I Fixed
Initially, the AI-generated mobile client used `http://localhost:8000` in `api.js` and did not enable CORS middleware on FastAPI. Because of this, the Expo Go app on a physical phone could not reach the backend. I fixed this by adding `CORSMiddleware` in `backend/main.py` and switching `BASE_URL` to the machine's local LAN IPv4 address.
S