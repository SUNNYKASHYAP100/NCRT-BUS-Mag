import { useState, useEffect } from 'react';
import api from '../../api/client';
import { CheckCircle, AlertCircle } from 'lucide-react';

export default function DriverNotices() {
  const [notices, setNotices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [marking, setMarking] = useState(null);

  useEffect(() => {
    fetchNotices();
  }, []);

  const fetchNotices = async () => {
    try {
      const response = await api.get('/notices');
      setNotices(response.data);
    } catch (error) {
      console.error('Error fetching notices', error);
    } finally {
      setLoading(false);
    }
  };

  const handleMarkRead = async (noticeId) => {
    try {
      setMarking(noticeId);
      await api.post(`/notices/${noticeId}/read`);
      // Update local state
      setNotices(prev => prev.map(n => 
        n.id === noticeId ? { ...n, is_read: true } : n
      ));
    } catch (error) {
      console.error('Failed to mark as read', error);
      alert('Failed to mark as read');
    } finally {
      setMarking(null);
    }
  };

  if (loading) return <div>Loading notices...</div>;

  const unreadNotices = notices.filter(n => !n.is_read);
  const readNotices = notices.filter(n => n.is_read);

  return (
    <div>
      <h2 style={{ marginBottom: '1rem' }}>Announcements</h2>
      
      {unreadNotices.length > 0 && (
        <div style={{ marginBottom: '2rem' }}>
          <h3 style={{ fontSize: '1rem', color: 'var(--status-warning)', marginBottom: '0.75rem' }}>
            New ({unreadNotices.length})
          </h3>
          {unreadNotices.map(notice => (
            <div key={notice.id} className="driver-card" style={{ borderLeft: '4px solid var(--status-warning)' }}>
              <div className="driver-card-header">
                <h3>{notice.title}</h3>
                <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                  {new Date(notice.created_at).toLocaleDateString()}
                </span>
              </div>
              <p style={{ color: 'var(--text-secondary)', marginBottom: '1rem', whiteSpace: 'pre-line' }}>
                {notice.body}
              </p>
              
              <button 
                className="btn-primary" 
                style={{ width: '100%', padding: '0.75rem' }}
                onClick={() => handleMarkRead(notice.id)}
                disabled={marking === notice.id}
              >
                {marking === notice.id ? 'Marking...' : notice.require_ack === 1 ? 'Acknowledge Reading' : 'Mark as Read'}
              </button>
            </div>
          ))}
        </div>
      )}

      <div>
        <h3 style={{ fontSize: '1rem', color: 'var(--text-secondary)', marginBottom: '0.75rem' }}>
          Previously Read
        </h3>
        {readNotices.length === 0 ? (
          <div className="driver-card" style={{ textAlign: 'center', color: 'var(--text-muted)' }}>
            No read notices.
          </div>
        ) : (
          readNotices.map(notice => (
            <div key={notice.id} className="driver-card" style={{ opacity: 0.8 }}>
              <div className="driver-card-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <h3 style={{ fontSize: '1rem' }}>{notice.title}</h3>
                <CheckCircle size={18} color="var(--status-success)" />
              </div>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem', whiteSpace: 'pre-line' }}>
                {notice.body}
              </p>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
