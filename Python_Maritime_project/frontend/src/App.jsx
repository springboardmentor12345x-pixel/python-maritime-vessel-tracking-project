import React, { useState, useEffect } from "react";
import Login from "./pages/Login";
import VesselList from "./pages/VesselList";

export default function App() {
  const [token, setToken] = useState(localStorage.getItem("access_token") || null);
  const [username, setUsername] = useState(localStorage.getItem("username") || null);

  useEffect(() => {
    if (token) {
      localStorage.setItem("access_token", token);
      localStorage.setItem("username", username || "");
    } else {
      localStorage.removeItem("access_token");
      localStorage.removeItem("username");
    }
  }, [token, username]);

  return (
    <div style={{ padding: 20 }}>
      <h2>Maritime (Week 1–2) — Simple Django + React</h2>
      {!token ? (
        <Login onLogin={(t, u) => { setToken(t); setUsername(u); }} />
      ) : (
        <div>
          <div style={{ marginBottom: 12 }}>
            Logged in as: <strong>{username}</strong>
            <button style={{ marginLeft: 12 }} onClick={() => { setToken(null); setUsername(null); }}>
              Logout
            </button>
          </div>
          <VesselList token={token} />
        </div>
      )}
    </div>
  );
}
