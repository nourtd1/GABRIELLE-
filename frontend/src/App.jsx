import { Routes, Route } from "react-router-dom";

import Nav from "./components/Nav";
import ProtectedRoute from "./components/ProtectedRoute";
import Dashboard from "./pages/Dashboard";
import Farms from "./pages/Farms";
import CropForm from "./pages/CropForm";
import LivestockForm from "./pages/LivestockForm";
import SalesForm from "./pages/SalesForm";
import ExpenseForm from "./pages/ExpenseForm";
import SyncStatus from "./pages/SyncStatus";
import Login from "./pages/Login";
import SignUp from "./pages/SignUp";

function App() {
  return (
    <>
      <Nav />
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/signup" element={<SignUp />} />
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <Dashboard />
            </ProtectedRoute>
          }
        />
        <Route
          path="/farms"
          element={
            <ProtectedRoute>
              <Farms />
            </ProtectedRoute>
          }
        />
        <Route
          path="/crops/new"
          element={
            <ProtectedRoute>
              <CropForm />
            </ProtectedRoute>
          }
        />
        <Route
          path="/livestock/new"
          element={
            <ProtectedRoute>
              <LivestockForm />
            </ProtectedRoute>
          }
        />
        <Route
          path="/sales/new"
          element={
            <ProtectedRoute>
              <SalesForm />
            </ProtectedRoute>
          }
        />
        <Route
          path="/expenses/new"
          element={
            <ProtectedRoute>
              <ExpenseForm />
            </ProtectedRoute>
          }
        />
        <Route
          path="/sync"
          element={
            <ProtectedRoute>
              <SyncStatus />
            </ProtectedRoute>
          }
        />
      </Routes>
    </>
  );
}

export default App;
