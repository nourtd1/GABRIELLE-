import { Link, useNavigate, useLocation } from "react-router-dom";
import { getTokens, setTokens } from "../services/api";

function Nav() {
  const navigate = useNavigate();
  const location = useLocation();
  const tokens = getTokens();

  const logout = () => {
    setTokens({});
    localStorage.removeItem("agrico_tokens");
    navigate("/login");
  };

  return (
    <nav className="nav-container">
      <div className="nav-content">
        <Link to="/" className="nav-logo">AGRICO</Link>
        {tokens?.access_token ? (
          <div className="nav-links">
            <Link 
              to="/" 
              className={`nav-link ${location.pathname === "/" ? "nav-link-active" : ""}`}
            >
              Dashboard
            </Link>
            <Link 
              to="/farms" 
              className={`nav-link ${location.pathname === "/farms" ? "nav-link-active" : ""}`}
            >
              Farms
            </Link>
            <Link 
              to="/crops/new" 
              className={`nav-link ${location.pathname === "/crops/new" ? "nav-link-active" : ""}`}
            >
              Crops
            </Link>
            <Link 
              to="/livestock/new" 
              className={`nav-link ${location.pathname === "/livestock/new" ? "nav-link-active" : ""}`}
            >
              Livestock
            </Link>
            <Link 
              to="/sales/new" 
              className={`nav-link ${location.pathname === "/sales/new" ? "nav-link-active" : ""}`}
            >
              Sales
            </Link>
            <Link 
              to="/expenses/new" 
              className={`nav-link ${location.pathname === "/expenses/new" ? "nav-link-active" : ""}`}
            >
              Expenses
            </Link>
            <Link 
              to="/sync" 
              className={`nav-link ${location.pathname === "/sync" ? "nav-link-active" : ""}`}
            >
              Sync
            </Link>
            <button onClick={logout} className="nav-logout">
              Logout
            </button>
          </div>
        ) : (
          <Link to="/login" className="nav-link">Login</Link>
        )}
      </div>
    </nav>
  );
}

export default Nav;
