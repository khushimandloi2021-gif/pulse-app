# In-memory database (server band hone par reset ho jayega)

USERS = {
    "+910000000001": {
        "phone": "+910000000001",
        "balance": 0  # Starting balance ₹0
    }
}

LISTENERS = {
    "listener_1": {
        "id": "listener_1",
        "name": "Asha"
    }
}

OTPS = {}    # { phone: { "code": "1234", "expires_at": timestamp } }
TOKENS = {}  # { token: phone }
CALLS = {}   # { call_id: { ...call details... } }