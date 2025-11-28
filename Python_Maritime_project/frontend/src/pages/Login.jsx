import React, { useState } from "react";
import { apiFetch } from "../api";

export default function Login({ onLogin }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [regMode, setRegMode] = useState(false);
  const [email, setEmail] = useState("");

  async function handleLogin(e) {
    e.preventDefault();
    try {
      const data = await apiFetch("/login/", "POST", null, { username, password });
      onLogin(data.access_token, data.username);
    } catch (err) {
      alert("Login failed: " + JSON.stringify(err.data || err));
    }
  }

  async function handleRegister(e) {
    e.preventDefault();
    try {
      const data = await apiFetch("/register/", "POST", null, { username, password, email });
      alert(JSON.stringify(data));
      setRegMode(false);
    } catch (err) {
      alert("Register failed: " + JSON.stringify(err.data || err));
    }
  }

  return (
    <div style={{ maxWidth: 420 }}>
      {regMode ? (
        <div>
          <h3>Register</h3>
          <form onSubmit={handleRegister}>
            <div>
              <input placeholder="username" value={username} onChange={(e) => setUsername(e.target.value)} />
            </div>
            <div>
              <input type="password" placeholder="password" value={password} onChange={(e) => setPassword(e.target.value)} />
            </div>
            <div>
              <input placeholder="email" value={email} onChange={(e) => setEmail(e.target.value)} />
            </div>
            <div style={{ marginTop: 8 }}>
              <button type="submit">Create account</button>
              <button type="button" onClick={() => setRegMode(false)} style={{ marginLeft: 8 }}>Cancel</button>
            </div>
          </form>
        </div>
      ) : (
        <div>
          <h3>Login</h3>
          <form onSubmit={handleLogin}>
            <div>
              <input placeholder="username" value={username} onChange={(e) => setUsername(e.target.value)} />
            </div>
            <div>
              <input type="password" placeholder="password" value={password} onChange={(e) => setPassword(e.target.value)} />
            </div>
            <div style={{ marginTop: 8 }}>
              <button type="submit">Login</button>
              <button type="button" onClick={() => setRegMode(true)} style={{ marginLeft: 8 }}>Register</button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
