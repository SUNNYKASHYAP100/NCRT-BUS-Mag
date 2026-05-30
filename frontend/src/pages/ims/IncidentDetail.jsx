import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import api from '../../api/client';
import { ArrowLeft, Clock, User, ShieldAlert, MessageSquare } from 'lucide-react';
import './Ims.css';

export default function IncidentDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [incident, setIncident] = useState(null);
  const [loading, setLoading] = useState(true);
  
  const [note, setNote] = useState('');
  const [newStatus, setNewStatus] = useState('');
  const [updating, setUpdating] = useState(false);

  useEffect(() => {
    fetchIncident();
  }, [id]);

  const fetchIncident = async () => {
    try {
      const response = await api.get(`/incidents/${id}`);
      setIncident(response.data);
      setNewStatus(response.data.status);
    } catch (error) {
      console.error('Error fetching incident', error);
    } finally {
      setLoading(false);
    }
  };

  const handleUpdate = async (e) => {
    e.preventDefault();
    if (!newStatus) return;
    
    setUpdating(true);
    try {
      await api.post(`/incidents/${id}/events`, {
        status: newStatus,
        note: note || undefined
      });
      setNote('');
      fetchIncident();
    } catch (error) {
      console.error('Failed to update', error);
      alert('Failed to update incident');
    } finally {
      setUpdating(false);
    }
  };

  if (loading) return <div className="p-6">Loading details...</div>;
  if (!incident) return <div className="p-6 text-muted">Incident not found.</div>;

  return (
    <div className="ims-page">
      <div className="page-header">
        <div className="flex-center gap-2">
          <button onClick={() => navigate('/ims')} className="btn-secondary" style={{ padding: '0.5rem' }}>
            <ArrowLeft size={18} />
          </button>
          <h2>Incident #{incident.id}</h2>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '1.5rem', alignItems: 'start' }}>
        
        {/* Left Column: Details & Timeline */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          
          <div className="surface p-6">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '1.5rem' }}>
              <div>
                <h3 style={{ fontSize: '1.5rem', marginBottom: '0.5rem', textTransform: 'capitalize' }}>
                  {incident.severity} - {incident.type}
                </h3>
                <div style={{ color: 'var(--text-secondary)' }}>
                  Reported by {incident.reporter?.full_name} on {new Date(incident.created_at).toLocaleString()}
                </div>
              </div>
              <span className={`status-badge large bg-${incident.status === 'open' ? 'red' : incident.status === 'resolved' ? 'green' : 'blue'}`}>
                {incident.status.replace('_', ' ').toUpperCase()}
              </span>
            </div>
            
            <div style={{ padding: '1rem', backgroundColor: 'var(--bg-base)', borderRadius: 'var(--radius-md)', marginBottom: '1.5rem', borderLeft: '4px solid var(--accent-primary)' }}>
              <p style={{ margin: 0, fontSize: '1.125rem', whiteSpace: 'pre-line' }}>{incident.description}</p>
            </div>
            
            <div className="inc-meta-grid" style={{ gridTemplateColumns: 'repeat(3, 1fr)' }}>
              <div className="meta-item">
                <span className="meta-label">Vehicle</span>
                <span className="mono font-bold">{incident.vehicle?.reg_no || 'N/A'}</span>
              </div>
              <div className="meta-item">
                <span className="meta-label">Depot</span>
                <span>{incident.depot?.name}</span>
              </div>
              <div className="meta-item">
                <span className="meta-label">Location</span>
                <span>{incident.location_lat ? `${incident.location_lat}, ${incident.location_lng}` : 'Unknown'}</span>
              </div>
            </div>
          </div>

          <div className="surface p-6">
            <h4 style={{ marginBottom: '1.5rem', borderBottom: '1px solid var(--border-light)', paddingBottom: '0.75rem' }}>Activity Timeline</h4>
            <div className="timeline">
              {incident.events?.map(event => (
                <div key={event.id} className="timeline-item">
                  <div className="timeline-icon">
                    {event.note ? <MessageSquare size={14} /> : <Clock size={14} />}
                  </div>
                  <div className="timeline-content">
                    <div className="timeline-header">
                      <span className="font-bold">{event.actor?.full_name}</span>
                      <span className="text-sm text-muted">{new Date(event.ts).toLocaleString()}</span>
                    </div>
                    {event.to_status !== event.from_status && (
                      <div className="status-change">
                        Changed status to <span className="font-bold">{event.to_status}</span>
                      </div>
                    )}
                    {event.note && (
                      <div className="timeline-note">{event.note}</div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Right Column: Actions */}
        <div className="surface p-6">
          <h4 style={{ marginBottom: '1.5rem' }}>Update Status</h4>
          
          <form onSubmit={handleUpdate} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <div className="form-group">
              <label>Status</label>
              <select value={newStatus} onChange={e => setNewStatus(e.target.value)}>
                <option value="open">Open</option>
                <option value="acknowledged">Acknowledged</option>
                <option value="in_progress">In Progress</option>
                <option value="resolved">Resolved</option>
                <option value="closed">Closed</option>
              </select>
            </div>
            
            <div className="form-group">
              <label>Add Note (Optional)</label>
              <textarea 
                value={note} 
                onChange={e => setNote(e.target.value)} 
                rows="4"
                placeholder="Log actions taken..."
              />
            </div>
            
            <button type="submit" className="btn-primary" disabled={updating}>
              {updating ? 'Updating...' : 'Post Update'}
            </button>
          </form>
        </div>
        
      </div>
    </div>
  );
}
