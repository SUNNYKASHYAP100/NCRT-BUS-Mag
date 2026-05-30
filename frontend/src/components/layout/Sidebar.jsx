import { NavLink } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { 
  Bus, LayoutDashboard, Map as MapIcon, 
  CalendarClock, ShieldAlert, MessageSquare 
} from 'lucide-react';

export default function Sidebar() {
  const { user } = useAuth();
  const role = user?.role;

  // Define nav items based on role
  const navItems = [
    { to: "/dashboard", icon: <LayoutDashboard size={20} />, label: "Dashboard", roles: ["admin", "control_operator", "depot_manager"] },
    { to: "/avls", icon: <MapIcon size={20} />, label: "Live Map (AVLS)", roles: ["admin", "control_operator", "depot_manager"] },
    { to: "/scheduling", icon: <CalendarClock size={20} />, label: "Scheduling", roles: ["admin", "depot_manager"] },
    { to: "/ims", icon: <ShieldAlert size={20} />, label: "Incidents (IMS)", roles: ["admin", "control_operator", "depot_manager"] },
    { to: "/cms", icon: <MessageSquare size={20} />, label: "Notices (CMS)", roles: ["admin"] },
  ];

  const visibleNavs = navItems.filter(item => item.roles.includes(role));

  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <Bus size={24} color="var(--accent-primary)" />
        <h2>NCRTC Fleet</h2>
      </div>
      
      <nav className="sidebar-nav">
        {visibleNavs.map((item) => (
          <NavLink 
            key={item.to} 
            to={item.to} 
            className={({ isActive }) => isActive ? "nav-item active" : "nav-item"}
          >
            {item.icon}
            <span>{item.label}</span>
          </NavLink>
        ))}
      </nav>
    </aside>
  );
}
