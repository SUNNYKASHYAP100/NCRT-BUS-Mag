import { useState, useEffect } from 'react';
import api from '../../api/client';
import { Bus, MapPin, Clock, Calendar, CheckCircle } from 'lucide-react';

export default function DriverDuty() {
  const [duty, setDuty] = useState(null);
  const [loading, setLoading] = useState(true);
  const [acking, setAcking] = useState(false);

  useEffect(() => {
    fetchTodayDuty();
  }, []);

  const fetchTodayDuty = async () => {
    try {
      setLoading(true);
      const today = new Date().toISOString().split('T')[0];
      const response = await api.get(`/duties/my-duty?date=${today}`);
      setDuty(response.data);
    } catch (error) {
      if (error.response?.status !== 404) {
        console.error('Error fetching duty', error);
      }
      setDuty(null);
    } finally {
      setLoading(false);
    }
  };

  const handleAcknowledge = async () => {
    try {
      setAcking(true);
      await api.put(`/duties/${duty.id}/acknowledge`);
      setDuty({ ...duty, status: 'acknowledged' });
    } catch (error) {
      console.error('Failed to acknowledge', error);
      alert('Failed to acknowledge duty');
    } finally {
      setAcking(false);
    }
  };

  if (loading) return <div>Loading your duty...</div>;

  if (!duty) {
    return (
      <div style={{ textAlign: 'center', padding: '2rem 1rem' }}>
        <div style={{ background: 'var(--bg-surface)', padding: '2rem', borderRadius: '50%', display: 'inline-flex', marginBottom: '1rem' }}>
          <Calendar size={48} color="var(--text-muted)" />
        </div>
        <h2>No Duty Today</h2>
        <p style={{ color: 'var(--text-secondary)', marginTop: '0.5rem' }}>
          You don't have any duties assigned for today, or it hasn't been published yet.
        </p>
      </div>
    );
  }

  return (
    <div>
      <h2 style={{ marginBottom: '1rem' }}>Today's Duty</h2>
      
      {duty.status === 'published' && (
        <div style={{ 
          background: 'rgba(245, 158, 11, 0.1)', 
          border: '1px solid rgba(245, 158, 11, 0.3)',
          padding: '1rem',
          borderRadius: 'var(--radius-md)',
          marginBottom: '1rem'
        }}>
          <h4 style={{ color: 'var(--status-warning)', margin: '0 0 0.5rem 0' }}>Action Required</h4>
          <p style={{ fontSize: '0.875rem', marginBottom: '1rem' }}>
            Please acknowledge this duty assignment to confirm you will report.
          </p>
          <button 
            className="btn-primary" 
            style={{ width: '100%', padding: '0.75rem' }}
            onClick={handleAcknowledge}
            disabled={acking}
          >
            {acking ? 'Acknowledging...' : 'Acknowledge Duty'}
          </button>
        </div>
      )}

      {duty.status === 'acknowledged' && (
        <div style={{ 
          display: 'flex', alignItems: 'center', gap: '0.5rem', 
          color: 'var(--status-success)', marginBottom: '1rem',
          background: 'rgba(16, 185, 129, 0.1)',
          padding: '0.75rem', borderRadius: 'var(--radius-md)'
        }}>
          <CheckCircle size={20} />
          <span style={{ fontWeight: 500 }}>Duty Acknowledged</span>
        </div>
      )}

      <div className="driver-card">
        <div className="driver-card-header" style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
          <div style={{ background: 'var(--bg-surface-hover)', padding: '0.5rem', borderRadius: 'var(--radius-md)' }}>
            <Bus size={24} color="var(--accent-primary)" />
          </div>
          <div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>Vehicle</div>
            <div className="mono" style={{ fontSize: '1.25rem', fontWeight: 'bold' }}>{duty.vehicle?.reg_no}</div>
          </div>
        </div>
        
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginTop: '1rem' }}>
          <div style={{ display: 'flex', alignItems: 'flex-start', gap: '0.75rem' }}>
            <MapPin size={20} color="var(--text-secondary)" style={{ marginTop: '0.25rem' }} />
            <div>
              <div style={{ fontWeight: 500 }}>{duty.route?.code}</div>
              <div style={{ color: 'var(--text-secondary)', fontSize: '0.875rem' }}>{duty.route?.name}</div>
            </div>
          </div>
          
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <Clock size={20} color="var(--text-secondary)" />
            <div className="mono" style={{ fontSize: '1.125rem' }}>
              {duty.start_time.substring(0, 5)} <span style={{ color: 'var(--text-muted)' }}>—</span> {duty.end_time.substring(0, 5)}
            </div>
          </div>
        </div>
      </div>
      
      {duty.status === 'acknowledged' && (
        <div className="driver-card" style={{ textAlign: 'center' }}>
          <h3 style={{ marginBottom: '1rem' }}>Trip Controls</h3>
          <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>
            GPS tracking will automatically start when the vehicle is turned on during this time window.
          </p>
        </div>
      )}
    </div>
  );
}
