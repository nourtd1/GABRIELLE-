import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";

import "../styles/login.css";
import { api } from "../services/api";

function SignUp() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState(false);
  const navigate = useNavigate();

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");

    // Validation
    if (password !== confirmPassword) {
      setError("Passwords do not match");
      return;
    }

    if (password.length < 6) {
      setError("Password must be at least 6 characters long");
      return;
    }

    try {
      await api.post("/auth/register", { email, password });
      setSuccess(true);
      // Redirect to login after 2 seconds
      setTimeout(() => {
        navigate("/login");
      }, 2000);
    } catch (err) {
      console.error("Registration error:", err);
      const errorMessage = err.response?.data?.detail || err.message || "Unable to create account";
      setError(`Error: ${errorMessage}`);
    }
  }

  if (success) {
    return (
      <div className="login-page">
        <section className="login-card" style={{ maxWidth: "500px", margin: "0 auto" }}>
          <h2>Account Created Successfully!</h2>
          <p className="subtitle" style={{ color: "green" }}>
            Your account has been created. Redirecting to login page...
          </p>
        </section>
      </div>
    );
  }

  return (
    <div className="login-page">
      <section className="login-hero">
        <h1>Create Your Account</h1>
        <p>
          Join AGRICO to manage your farm operations efficiently. Create your account
          to start tracking your crops, livestock, and financial activities.
        </p>
        <div>
          <p style={{ fontWeight: 600, marginBottom: "0.5rem" }}>Already have an account?</p>
          <Link
            to="/login"
            style={{
              display: "inline-block",
              padding: "0.5rem 1rem",
              backgroundColor: "rgba(255, 255, 255, 0.2)",
              border: "1px solid rgba(255, 255, 255, 0.3)",
              borderRadius: "4px",
              color: "white",
              textDecoration: "none",
              fontSize: "0.9rem",
            }}
          >
            Sign in instead
          </Link>
        </div>
      </section>

      <section className="login-card">
        <h2>Sign Up</h2>
        <p className="subtitle">Create a new account to get started with AGRICO.</p>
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
              placeholder="At least 6 characters"
              required
              minLength={6}
            />
          </div>
          <div className="login-field">
            <label htmlFor="confirmPassword">Confirm Password</label>
            <input
              id="confirmPassword"
              type="password"
              value={confirmPassword}
              onChange={(event) => setConfirmPassword(event.target.value)}
              placeholder="Re-enter your password"
              required
              minLength={6}
            />
          </div>
          <button type="submit" className="login-button">
            Create Account
          </button>
        </form>
        <p style={{ marginTop: "1rem", textAlign: "center", fontSize: "0.9rem", color: "#666" }}>
          Already have an account?{" "}
          <Link to="/login" style={{ color: "#2b825b", textDecoration: "underline" }}>
            Sign in
          </Link>
        </p>
      </section>
    </div>
  );
}

export default SignUp;

