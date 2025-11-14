import { Navigate } from "react-router-dom";
import { getTokens } from "../services/api";

function ProtectedRoute({ children }) {
  const tokens = getTokens();
  if (!tokens?.access_token) {
    return <Navigate to="/login" replace />;
  }
  return children;
}

export default ProtectedRoute;
