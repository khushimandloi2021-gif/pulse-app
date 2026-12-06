import React, { useState, useEffect } from "react";
import { View, Text, TextInput, Button, StyleSheet, Alert } from "react-native";
import * as api from "./api";

export default function App() {
  const [screen, setScreen] = useState("login");
  const [phone, setPhone] = useState("+910000000001");
  const [otp, setOtp] = useState("");
  const [devOtp, setDevOtp] = useState("");
  const [token, setToken] = useState(null);

  const [balance, setBalance] = useState(0);
  const [isStarting, setIsStarting] = useState(false);

  const [callId, setCallId] = useState(null);
  const [elapsed, setElapsed] = useState(0);

  useEffect(() => {
    if (screen !== "call" || !callId) return;

    const timer = setInterval(async () => {
      try {
        const data = await api.sendHeartbeat(token, callId);
        setElapsed(data.elapsed_seconds);
        setBalance(data.remaining_balance);

        if (data.status === "ended") {
          clearInterval(timer);
          Alert.alert("Call Ended", "Balance reached ₹0.");
          setCallId(null);
          setScreen("home");
        }
      } catch (err) {
        console.log("Heartbeat error:", err);
      }
    }, 15000);

    return () => clearInterval(timer);
  }, [screen, callId]);

  const handleSendOtp = async () => {
    const data = await api.requestOtp(phone);
    setDevOtp(data.dev_otp);
    setOtp(data.dev_otp);
  };

  const handleVerifyOtp = async () => {
    try {
      const data = await api.verifyOtp(phone, otp);
      setToken(data.token);
      const wallet = await api.getWallet(data.token);
      setBalance(wallet.balance);
      setScreen("home");
    } catch (e) {
      Alert.alert("Error", "Invalid OTP");
    }
  };

  const handleTopUp = async () => {
    const data = await api.topUpWallet(token, 5);
    setBalance(data.balance);
  };

  const handleStartCall = async () => {
    if (isStarting) return;
    setIsStarting(true);
    try {
      const data = await api.startCall(token, "listener_1");
      setCallId(data.call_id);
      setElapsed(data.elapsed_seconds);
      setBalance(data.remaining_balance);
      setScreen("call");
    } catch (e) {
      Alert.alert("Cannot Call", e.message);
    } finally {
      setIsStarting(false);
    }
  };

  const handleEndCall = async () => {
    const data = await api.endCall(token, callId);
    setBalance(data.remaining_balance);
    setCallId(null);
    setScreen("home");
  };

  if (screen === "login") {
    return (
      <View style={styles.container}>
        <Text style={styles.title}>Pulse Login</Text>
        <TextInput style={styles.input} value={phone} onChangeText={setPhone} />
        <Button title="Send OTP" onPress={handleSendOtp} />
        {devOtp ? <Text style={styles.info}>Mock OTP: {devOtp}</Text> : null}
        <TextInput
          style={styles.input}
          placeholder="Enter OTP"
          value={otp}
          onChangeText={setOtp}
        />
        <Button title="Verify & Login" onPress={handleVerifyOtp} />
      </View>
    );
  }

  if (screen === "home") {
    return (
      <View style={styles.container}>
        <Text style={styles.title}>Wallet Balance: ₹{balance}</Text>
        <Button title="Top Up +₹5" onPress={handleTopUp} />
        <View style={styles.spacer} />
        <Text style={styles.subtitle}>Listener: Asha (₹1 / min)</Text>
        <Button
          title={isStarting ? "Starting..." : "Call Asha"}
          onPress={handleStartCall}
          disabled={isStarting}
        />
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <Text style={styles.title}>On Call with Asha</Text>
      <Text style={styles.info}>Elapsed Time: {elapsed} sec</Text>
      <Text style={styles.info}>Remaining Balance: ₹{balance}</Text>
      <View style={styles.spacer} />
      <Button title="End Call" color="red" onPress={handleEndCall} />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, justifyContent: "center", padding: 24, gap: 12 },
  title: { fontSize: 24, fontWeight: "bold", textAlign: "center", marginBottom: 10 },
  subtitle: { fontSize: 18, textAlign: "center" },
  info: { fontSize: 16, textAlign: "center", color: "gray" },
  input: { borderWidth: 1, borderColor: "#ccc", padding: 10, borderRadius: 6 },
  spacer: { height: 20 },
});