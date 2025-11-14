import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";

import "../styles/login.css";
import { api, setTokens } from "../services/api";

function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const navigate = useNavigate();

  async function handleSubmit(event) {
    event.preventDefault();
    try {
      const { data } = await api.post("/auth/login", { email, password });
      setTokens(data);
      navigate("/");
    } catch (err) {
      console.error("Login error:", err);
      const errorMessage = err.response?.data?.detail || err.message || "Unable to connect";
      setError(`Error: ${errorMessage} (${err.response?.status || "N/A"})`);
    }
  }

  return (
    <div className="login-page">
      <section className="login-hero">
        <h1>Welcome to AGRICO</h1>
        <p>
          Manage your crops, livestock, and financial flows from a modern platform,
          designed for Rwandan farmers. Sign in to access your data and
          synchronize your activity, even with low connectivity.
        </p>
        <div>
          <p style={{ fontWeight: 600, marginBottom: "0.25rem" }}>Demo access:</p>
          <p style={{ margin: 0 }}>Email: <strong>farmer@agrico.rw</strong></p>
          <p style={{ margin: 0 }}>Password: <strong>password123</strong></p>
          <button
            type="button"
            onClick={() => {
              setEmail("farmer@agrico.rw");
              setPassword("password123");
            }}
            style={{
              marginTop: "0.5rem",
              padding: "0.5rem 1rem",
              backgroundColor: "rgba(255, 255, 255, 0.2)",
              border: "1px solid rgba(255, 255, 255, 0.3)",
              borderRadius: "4px",
              color: "white",
              cursor: "pointer",
              fontSize: "0.9rem",
            }}
          >
            Use demo credentials
          </button>
        </div>
      </section>

      <section className="login-card">
        <h2>Login</h2>
        <p className="subtitle">Enter your credentials to access the AGRICO dashboard.</p>
        {error && <div className="login-error">{error}</div>}
        <form onSubmit={handleSubmit} className="login-form">
          <div className="login-field">
            <label htmlFor="email">Email address</label>
            <input
              id="email"
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              placeholder="e.g. farmer@agrico.rw"
              required
            />
          </div>
          <div className="login-field">
            <label htmlFor="password">Password</label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              placeholder="••••••••"
              required
            />
          </div>
          <button type="submit" className="login-button">
            Sign in
          </button>
        </form>
        <p style={{ marginTop: "1rem", textAlign: "center", fontSize: "0.9rem", color: "#666" }}>
          Don't have an account?{" "}
          <Link to="/signup" style={{ color: "#2b825b", textDecoration: "underline" }}>
            Create one
          </Link>
        </p>
      </section>
    </div>
  );
}

export default Login;
