const BASE_URL = "http://192.168.29.130:8000";

export async function requestOtp(phone) {
  const res = await fetch(`${BASE_URL}/auth/otp/request`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ phone }),
  });
  return res.json();
}

export async function verifyOtp(phone, code) {
  const res = await fetch(`${BASE_URL}/auth/otp/verify`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ phone, code }),
  });
  if (!res.ok) throw new Error("Invalid OTP");
  return res.json();
}

export async function getWallet(token) {
  const res = await fetch(`${BASE_URL}/wallet`, {
    headers: { Authorization: token },
  });
  return res.json();
}

export async function topUpWallet(token, amount) {
  const res = await fetch(`${BASE_URL}/wallet/topups`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: token },
    body: JSON.stringify({ amount }),
  });
  return res.json();
}

export async function startCall(token, listenerId) {
  const res = await fetch(`${BASE_URL}/calls`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: token },
    body: JSON.stringify({ listener_id: listenerId }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || "Could not start call");
  return data;
}

export async function sendHeartbeat(token, callId) {
  const res = await fetch(`${BASE_URL}/calls/${callId}/heartbeat`, {
    method: "POST",
    headers: { Authorization: token },
  });
  return res.json();
}

export async function endCall(token, callId) {
  const res = await fetch(`${BASE_URL}/calls/${callId}/end`, {
    method: "POST",
    headers: { Authorization: token },
  });
  return res.json();
}