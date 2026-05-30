import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { Link } from 'react-router-dom';
import api from '../api/client';
import { Bus, ShieldAlert, CalendarClock, MessageSquare } from 'lucide-react';

export default function Dashboard() {
  const { user } = useAuth();
  const [stats, setStats] = useState({
    vehicles: 0,
    incidents: 0,
    duties: 0,
    notices: 0
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const today = new Date().toISOString().split('T')[0];
        
        // Parallel fetch for dashboard stats
        const [vRes, iRes, dRes, nRes] = await Promise.all([
          api.get('/gps/live'),
          api.get('/incidents?status=open,in_progress,acknowledged'),
          api.get(`/duties?date=${today}&status=draft,published`),
          api.get('/notices')
        ]);
        
        setStats({
          vehicles: vRes.data.length,
          incidents: iRes.data.length,
          duties: dRes.data.length,
          notices: nRes.data.filter(n => !n.is_read).length
        });
      } catch (error) {
        console.error('Failed to fetch dashboard stats', error);
      } finally {
        setLoading(false);
      }
    };
    
    fetchStats();
  }, []);

  return (
    <div className="dashboard-page">
      <div className="welcome-banner surface" style={{ padding: '2rem', marginBottom: '2rem', background: 'linear-gradient(135deg, rgba(30,41,59,0.9), rgba(15,23,42,0.9))' }}>
        <h2 style={{ fontSize: '1.75rem', marginBottom: '0.5rem' }}>Welcome back, {user?.full_name}</h2>
        <p style={{ color: 'var(--text-secondary)' }}>
          You are logged in as <strong style={{ textTransform: 'capitalize', color: 'var(--text-primary)' }}>{user?.role.replace('_', ' ')}</strong>
          {user?.depot_id && ` at Depot #${user?.depot_id}`}.
        </p>
      </div>
      
      {loading ? (
        <div style={{ textAlign: 'center', padding: '2rem', color: 'var(--text-muted)' }}>Loading system overview...</div>
      ) : (
        <div className="stats-grid" style={{ 
          display: 'grid', 
          gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', 
          gap: '1.5rem' 
        }}>
          
          <Link to="/avls/live" className="stat-card surface" style={{ padding: '1.5rem', display: 'block', textDecoration: 'none', transition: 'transform 0.2s', border: '1px solid var(--border)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
              <h3 style={{ color: 'var(--text-secondary)', fontSize: '1rem', margin: 0 }}>Active Vehicles</h3>
              <div style={{ background: 'rgba(16, 185, 129, 0.1)', padding: '0.5rem', borderRadius: '50%' }}>
                <Bus size={20} color="var(--status-success)" />
              </div>
            </div>
            <p className="mono" style={{ fontSize: '2.5rem', fontWeight: 'bold', color: 'var(--text-primary)', marginTop: '0.5rem' }}>
              {stats.vehicles}
            </p>
            <div style={{ fontSize: '0.875rem', color: 'var(--status-success)', marginTop: '0.5rem' }}>
              Tracking live via AVLS
            </div>
          </Link>

          <Link to="/ims" className="stat-card surface" style={{ padding: '1.5rem', display: 'block', textDecoration: 'none', transition: 'transform 0.2s', border: '1px solid var(--border)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
              <h3 style={{ color: 'var(--text-secondary)', fontSize: '1rem', margin: 0 }}>Open Incidents</h3>
              <div style={{ background: 'rgba(239, 68, 68, 0.1)', padding: '0.5rem', borderRadius: '50%' }}>
                <ShieldAlert size={20} color="var(--status-danger)" />
              </div>
            </div>
            <p className="mono" style={{ fontSize: '2.5rem', fontWeight: 'bold', color: 'var(--text-primary)', marginTop: '0.5rem' }}>
              {stats.incidents}
            </p>
            <div style={{ fontSize: '0.875rem', color: 'var(--status-danger)', marginTop: '0.5rem' }}>
              Requires attention in IMS
            </div>
          </Link>

          <Link to="/scheduling" className="stat-card surface" style={{ padding: '1.5rem', display: 'block', textDecoration: 'none', transition: 'transform 0.2s', border: '1px solid var(--border)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
              <h3 style={{ color: 'var(--text-secondary)', fontSize: '1rem', margin: 0 }}>Pending Duties</h3>
              <div style={{ background: 'rgba(245, 158, 11, 0.1)', padding: '0.5rem', borderRadius: '50%' }}>
                <CalendarClock size={20} color="var(--status-warning)" />
              </div>
            </div>
            <p className="mono" style={{ fontSize: '2.5rem', fontWeight: 'bold', color: 'var(--text-primary)', marginTop: '0.5rem' }}>
              {stats.duties}
            </p>
            <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginTop: '0.5rem' }}>
              Scheduled for today
            </div>
          </Link>

          <Link to="/cms" className="stat-card surface" style={{ padding: '1.5rem', display: 'block', textDecoration: 'none', transition: 'transform 0.2s', border: '1px solid var(--border)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
              <h3 style={{ color: 'var(--text-secondary)', fontSize: '1rem', margin: 0 }}>Unread Notices</h3>
              <div style={{ background: 'rgba(59, 130, 246, 0.1)', padding: '0.5rem', borderRadius: '50%' }}>
                <MessageSquare size={20} color="var(--accent-primary)" />
              </div>
            </div>
            <p className="mono" style={{ fontSize: '2.5rem', fontWeight: 'bold', color: 'var(--text-primary)', marginTop: '0.5rem' }}>
              {stats.notices}
            </p>
            <div style={{ fontSize: '0.875rem', color: 'var(--accent-primary)', marginTop: '0.5rem' }}>
              Awaiting your review
            </div>
          </Link>

        </div>
      )}
      
      {/* Quick Action Area */}
      <div style={{ marginTop: '2rem' }}>
        <h3 style={{ marginBottom: '1rem', fontSize: '1.25rem' }}>Quick Actions</h3>
        <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
          <Link to="/cms/new" className="btn-primary" style={{ padding: '0.75rem 1.5rem', textDecoration: 'none', borderRadius: 'var(--radius-md)' }}>
            Publish Notice
          </Link>
          <Link to="/scheduling/new" className="btn-secondary" style={{ padding: '0.75rem 1.5rem', textDecoration: 'none', borderRadius: 'var(--radius-md)', background: 'var(--bg-surface)' }}>
            Assign Duty
          </Link>
        </div>
      </div>
    </div>
  );
}
