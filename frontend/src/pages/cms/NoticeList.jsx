import { useState, useEffect } from 'react';
import { useAuth } from '../../context/AuthContext';
import api from '../../api/client';
import { Plus, Eye, EyeOff, CheckCircle } from 'lucide-react';
import { Link } from 'react-router-dom';
import './NoticeList.css';

export default function NoticeList() {
  const [notices, setNotices] = useState([]);
  const [loading, setLoading] = useState(true);
  const { user } = useAuth();
  
  useEffect(() => {
    fetchNotices();
  }, []);

  const fetchNotices = async () => {
    try {
      setLoading(true);
      const response = await api.get('/notices');
      setNotices(response.data);
    } catch (error) {
      console.error('Error fetching notices:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div className="p-6">Loading notices...</div>;

  return (
    <div className="notices-page">
      <div className="page-header">
        <div>
          <h2>Notice Management</h2>
          <p className="text-secondary">Publish announcements and track read receipts.</p>
        </div>
        {user?.role === 'admin' && (
          <Link to="/cms/new" className="btn-primary flex-center gap-2">
            <Plus size={18} /> New Notice
          </Link>
        )}
      </div>

      <div className="notices-list">
        {notices.length === 0 ? (
          <div className="surface p-6 empty-state">No notices found.</div>
        ) : (
          notices.map((notice) => (
            <div key={notice.id} className="notice-card surface">
              <div className="notice-header">
                <h3>{notice.title}</h3>
                <span className="notice-date">
                  {new Date(notice.created_at).toLocaleDateString()}
                </span>
              </div>
              
              <div className="notice-body">
                <p>{notice.body}</p>
              </div>
              
              <div className="notice-footer">
                <div className="notice-meta">
                  <span className="badge">
                    Target: {JSON.parse(notice.audience_json).target || 'all'}
                  </span>
                  {notice.require_ack === 1 && (
                    <span className="badge badge-warning">Requires Ack</span>
                  )}
                </div>
                
                <div className="notice-actions">
                  {user?.role === 'admin' && (
                    <Link to={`/cms/${notice.id}/receipts`} className="btn-secondary text-sm">
                      <Eye size={16} /> View {notice.read_count} Receipts
                    </Link>
                  )}
                  {user?.role !== 'admin' && (
                    notice.is_read ? (
                      <span className="status-badge success"><CheckCircle size={16}/> Read</span>
                    ) : (
                      <button className="btn-primary text-sm">Mark as Read</button>
                    )
                  )}
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
