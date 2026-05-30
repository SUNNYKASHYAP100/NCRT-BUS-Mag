import { useAuth } from '../../context/AuthContext';
import { LogOut } from 'lucide-react';
import { useLocation } from 'react-router-dom';

export default function Topbar() {
  const { user, logout } = useAuth();
  const location = useLocation();
  
  // Quick hack to get page title from path
  const getPageTitle = () => {
    const path = location.pathname;
    if (path.includes('dashboard')) return 'Dashboard';
    if (path.includes('avls')) return 'AVLS Live Map';
    if (path.includes('scheduling')) return 'Scheduling & Roster';
    if (path.includes('ims')) return 'Incident Management';
    if (path.includes('cms')) return 'Notice Management';
    return 'NCRTC Bus Management';
  };

  const getInitials = (name) => {
    if (!name) return 'U';
    return name.split(' ').map(n => n[0]).join('').substring(0, 2).toUpperCase();
  };

  return (
    <header className="topbar">
      <div className="topbar-left">
        <h1 className="page-title">{getPageTitle()}</h1>
      </div>
      
      <div className="topbar-right">
        {user && (
          <div className="user-profile">
            <div className="avatar">
              {getInitials(user.full_name)}
            </div>
            <div className="user-info">
              <span className="user-name">{user.full_name}</span>
              <span className="user-role">{user.role.replace('_', ' ')}</span>
            </div>
          </div>
        )}
        
        <button className="logout-btn" onClick={logout} title="Logout">
          <LogOut size={20} />
        </button>
      </div>
    </header>
  );
}
