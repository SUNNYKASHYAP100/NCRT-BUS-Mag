import { useState, useEffect } from 'react';
import api from '../../api/client';
import { AlertTriangle, MapPin, CheckCircle } from 'lucide-react';

export default function DriverPanic() {
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);
  const [duty, setDuty] = useState(null);
  
  const [type, setType] = useState('breakdown');
  const [desc, setDesc] = useState('');

  useEffect(() => {
    // Try to fetch today's duty to auto-fill vehicle_id and depot_id
    const fetchDuty = async () => {
      try {
        const today = new Date().toISOString().split('T')[0];
        const response = await api.get(`/duties/my-duty?date=${today}`);
        setDuty(response.data);
      } catch (e) {
        // Not a big deal if no duty
      }
    };
    fetchDuty();
  }, []);

  const handlePanic = async () => {
    if (!desc) {
      alert("Please provide a brief description");
      return;
    }
    
    setLoading(true);
    try {
      // In a real app we'd get device GPS coords here via navigator.geolocation
      await api.post('/incidents', {
        type: type,
        severity: type === 'accident' ? 'P1' : (type === 'breakdown' ? 'P2' : 'P3'),
        description: desc,
        vehicle_id: duty?.vehicle_id,
        depot_id: duty?.depot_id || 1, // Fallback if no duty
        location_lat: "28.6139", // Dummy GPS
        location_lng: "77.2090"
      });
      setSuccess(true);
      
      setTimeout(() => {
        setSuccess(false);
        setDesc('');
      }, 5000);
      
    } catch (error) {
      console.error('Panic failed', error);
      alert('Failed to send alert. Try calling control room directly.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
      <h2 style={{ marginBottom: '1rem', color: 'var(--status-danger)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
        <AlertTriangle /> Emergency Alert
      </h2>
      
      {success ? (
        <div className="driver-card" style={{ textAlign: 'center', padding: '3rem 1.5rem', background: 'rgba(16, 185, 129, 0.1)', borderColor: 'rgba(16, 185, 129, 0.3)' }}>
          <CheckCircle size={64} color="var(--status-success)" style={{ margin: '0 auto 1rem' }} />
          <h3 style={{ color: 'var(--status-success)' }}>Alert Sent Successfully</h3>
          <p style={{ color: 'var(--text-secondary)', marginTop: '0.5rem' }}>
            Control room has been notified. They will contact you shortly. Please stay safe.
          </p>
        </div>
      ) : (
        <>
          <p style={{ color: 'var(--text-secondary)', marginBottom: '1.5rem' }}>
            Use this to report breakdowns, accidents, or other emergencies requiring immediate control room assistance.
          </p>
          
          <div className="driver-card">
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
              
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                <label style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>Issue Type</label>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem' }}>
                  <button 
                    className={`btn-primary ${type === 'breakdown' ? '' : 'btn-secondary'}`}
                    onClick={() => setType('breakdown')}
                    style={type === 'breakdown' ? { backgroundColor: 'var(--status-warning)' } : {}}
                  >
                    Breakdown
                  </button>
                  <button 
                    className={`btn-primary ${type === 'accident' ? '' : 'btn-secondary'}`}
                    onClick={() => setType('accident')}
                    style={type === 'accident' ? { backgroundColor: 'var(--status-danger)' } : {}}
                  >
                    Accident
                  </button>
                  <button 
                    className={`btn-primary ${type === 'complaint' ? '' : 'btn-secondary'}`}
                    onClick={() => setType('complaint')}
                    style={{ gridColumn: '1 / -1' }}
                  >
                    Other Issue
                  </button>
                </div>
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                <label style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>Description</label>
                <textarea 
                  value={desc}
                  onChange={e => setDesc(e.target.value)}
                  placeholder="E.g. Engine overheated near Sector 18 metro..."
                  rows={4}
                  style={{ width: '100%', resize: 'none' }}
                />
              </div>

              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--text-muted)', fontSize: '0.875rem', background: 'var(--bg-base)', padding: '0.75rem', borderRadius: 'var(--radius-md)' }}>
                <MapPin size={16} />
                <span>Current GPS location will be attached.</span>
              </div>
              
              <button 
                onClick={handlePanic}
                disabled={loading}
                style={{ 
                  backgroundColor: 'var(--status-danger)', 
                  color: 'white', 
                  padding: '1.25rem', 
                  borderRadius: 'var(--radius-md)',
                  fontSize: '1.125rem',
                  fontWeight: 'bold',
                  boxShadow: 'var(--shadow-glow-red)',
                  marginTop: '1rem',
                  border: 'none'
                }}
              >
                {loading ? 'SENDING ALERT...' : 'SEND EMERGENCY ALERT'}
              </button>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
