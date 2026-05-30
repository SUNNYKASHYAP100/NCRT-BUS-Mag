import { Outlet, NavLink, Navigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { LogOut, LayoutDashboard, MessageSquare, AlertTriangle } from 'lucide-react';
import './DriverLayout.css';

export default function DriverLayout() {
  const { user, logout, loading } = useAuth();
  
  if (loading) return <div className="loader-full">Loading...</div>;
  if (!user) return <Navigate to="/login" replace />;
  
  if (user.role !== 'driver' && user.role !== 'conductor') {
    return <Navigate to="/dashboard" replace />;
  }

  return (
    <div className="driver-layout">
      <header className="driver-header">
        <div className="driver-profile">
          <div className="driver-avatar">{user.full_name.charAt(0)}</div>
          <div>
            <div className="driver-name">{user.full_name}</div>
            <div className="driver-role">{user.role}</div>
          </div>
        </div>
        <button onClick={logout} className="driver-logout">
          <LogOut size={20} />
        </button>
      </header>

      <main className="driver-main">
        <Outlet />
      </main>

      <nav className="driver-bottom-nav">
        <NavLink to="/driver" end className={({isActive}) => isActive ? "driver-nav-item active" : "driver-nav-item"}>
          <LayoutDashboard size={24} />
          <span>Duty</span>
        </NavLink>
        
        <NavLink to="/driver/notices" className={({isActive}) => isActive ? "driver-nav-item active" : "driver-nav-item"}>
          <MessageSquare size={24} />
          <span>Notices</span>
        </NavLink>
        
        <NavLink to="/driver/panic" className={({isActive}) => isActive ? "driver-nav-item active" : "driver-nav-item"}>
          <AlertTriangle size={24} />
          <span>Panic</span>
        </NavLink>
      </nav>
    </div>
  );
}
