import { Routes, Route, Navigate, Outlet } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import Sidebar from './Sidebar';
import Topbar from './Topbar';
import './DashboardLayout.css';

// Protected Route wrapper
const ProtectedRoute = ({ allowedRoles }) => {
  const { user, loading } = useAuth();
  
  if (loading) return <div className="loader-full">Loading...</div>;
  if (!user) return <Navigate to="/login" replace />;
  
  if (allowedRoles && !allowedRoles.includes(user.role)) {
    // If driver somehow hits here, redirect to driver app
    if (user.role === 'driver') return <Navigate to="/driver" replace />;
    // Otherwise generic unauthorized
    return <div className="unauthorized">You do not have permission to view this page.</div>;
  }
  
  return (
    <div className="dashboard-layout">
      <Sidebar />
      <div className="dashboard-main">
        <Topbar />
        <main className="dashboard-content">
          <Outlet />
        </main>
      </div>
    </div>
  );
};

export default ProtectedRoute;
