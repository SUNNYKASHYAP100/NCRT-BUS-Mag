import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api from '../../api/client';
import { useAuth } from '../../context/AuthContext';
import { AlertTriangle, Clock, CheckCircle, ShieldAlert } from 'lucide-react';
import './Ims.css';

export default function IncidentList() {
  const [incidents, setIncidents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('active'); // active or all
  const { user } = useAuth();

  useEffect(() => {
    fetchIncidents();
  }, [filter]);

  const fetchIncidents = async () => {
    try {
      setLoading(true);
      const url = filter === 'active' 
        ? '/incidents?status=open,acknowledged,in_progress' 
        : '/incidents';
      const response = await api.get(url);
      setIncidents(response.data);
    } catch (error) {
      console.error('Error fetching incidents', error);
    } finally {
      setLoading(false);
    }
  };

  const getSeverityColor = (sev) => {
    if (sev === 'P1') return 'var(--status-danger)';
    if (sev === 'P2') return 'var(--status-warning)';
    return 'var(--accent-primary)';
  };

  const getStatusBadge = (status) => {
    switch (status) {
      case 'open': return <span className="status-badge bg-red">Open</span>;
      case 'acknowledged': return <span className="status-badge bg-orange">Acknowledged</span>;
      case 'in_progress': return <span className="status-badge bg-blue">In Progress</span>;
      case 'resolved': return <span className="status-badge bg-green">Resolved</span>;
      case 'closed': return <span className="status-badge bg-gray">Closed</span>;
      default: return <span className="status-badge">{status}</span>;
    }
  };

  return (
    <div className="ims-page">
      <div className="page-header">
        <div>
          <h2>Incident Management</h2>
          <p className="text-secondary">Track and resolve field issues, breakdowns, and emergencies.</p>
        </div>
      </div>

      <div className="surface p-4" style={{ marginBottom: '1.5rem', display: 'flex', gap: '1rem', alignItems: 'center' }}>
        <button 
          className={`btn-filter ${filter === 'active' ? 'active' : ''}`}
          onClick={() => setFilter('active')}
        >
          Active Incidents
        </button>
        <button 
          className={`btn-filter ${filter === 'all' ? 'active' : ''}`}
          onClick={() => setFilter('all')}
        >
          All History
        </button>
      </div>

      <div className="incidents-grid">
        {loading ? (
          <div className="p-6 col-span-full text-center">Loading incidents...</div>
        ) : incidents.length === 0 ? (
          <div className="p-6 col-span-full text-center text-muted surface">No incidents found.</div>
        ) : (
          incidents.map(inc => (
            <Link to={`/ims/${inc.id}`} key={inc.id} className="incident-card surface">
              <div className="inc-card-header">
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                  <div style={{ 
                    width: '12px', height: '12px', borderRadius: '50%', 
                    backgroundColor: getSeverityColor(inc.severity) 
                  }}></div>
                  <h3 style={{ margin: 0, fontSize: '1.125rem' }}>{inc.type.toUpperCase()}</h3>
                </div>
                {getStatusBadge(inc.status)}
              </div>
              
              <div className="inc-card-body">
                <p className="inc-desc">{inc.description}</p>
                
                <div className="inc-meta-grid">
                  <div className="meta-item">
                    <span className="meta-label">Vehicle</span>
                    <span className="mono">{inc.vehicle?.reg_no || 'N/A'}</span>
                  </div>
                  <div className="meta-item">
                    <span className="meta-label">Reported By</span>
                    <span>{inc.reporter?.full_name}</span>
                  </div>
                  <div className="meta-item">
                    <span className="meta-label">Time</span>
                    <span>{new Date(inc.created_at).toLocaleString()}</span>
                  </div>
                </div>
              </div>
            </Link>
          ))
        )}
      </div>
    </div>
  );
}
