import { NavLink, Outlet } from 'react-router-dom';

export default function AvlsModule() {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
      <div className="surface" style={{ display: 'flex', gap: '1rem', padding: '0.5rem 1rem', marginBottom: '1rem', borderRadius: 'var(--radius-md)' }}>
        <NavLink 
          to="/avls/live" 
          className={({isActive}) => isActive ? "text-primary font-bold" : "text-secondary"}
          style={{ padding: '0.5rem 1rem', textDecoration: 'none' }}
        >
          Live Map
        </NavLink>
        <NavLink 
          to="/avls/history" 
          className={({isActive}) => isActive ? "text-primary font-bold" : "text-secondary"}
          style={{ padding: '0.5rem 1rem', textDecoration: 'none' }}
        >
          History Playback
        </NavLink>
      </div>
      <div style={{ flex: 1, position: 'relative' }}>
        <Outlet />
      </div>
    </div>
  );
}
