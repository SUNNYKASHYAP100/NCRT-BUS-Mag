import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import api from '../../api/client';
import { ArrowLeft, CheckCircle, XCircle } from 'lucide-react';

export default function NoticeReadReceipts() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchReceipts = async () => {
      try {
        const response = await api.get(`/notices/${id}/receipts`);
        setData(response.data);
      } catch (error) {
        console.error('Failed to fetch receipts', error);
      } finally {
        setLoading(false);
      }
    };
    fetchReceipts();
  }, [id]);

  if (loading) return <div className="p-6">Loading receipts...</div>;
  if (!data) return <div className="p-6 text-secondary">Notice not found or error loading receipts.</div>;

  const total = data.read.length + data.unread.length;
  const readPct = total > 0 ? Math.round((data.read.length / total) * 100) : 0;

  return (
    <div className="notices-page">
      <div className="page-header">
        <div className="flex-center gap-2">
          <button onClick={() => navigate('/cms')} className="btn-secondary" style={{ padding: '0.5rem' }}>
            <ArrowLeft size={18} />
          </button>
          <h2>Read Receipts</h2>
        </div>
      </div>

      <div className="surface p-6" style={{ marginBottom: '1.5rem' }}>
        <h3>{data.title}</h3>
        <div style={{ display: 'flex', gap: '2rem', marginTop: '1rem' }}>
          <div>
            <div className="text-secondary text-sm">Total Audience</div>
            <div className="mono" style={{ fontSize: '1.5rem' }}>{total}</div>
          </div>
          <div>
            <div className="text-secondary text-sm">Read</div>
            <div className="mono" style={{ fontSize: '1.5rem', color: 'var(--status-success)' }}>{data.read.length}</div>
          </div>
          <div>
            <div className="text-secondary text-sm">Unread</div>
            <div className="mono" style={{ fontSize: '1.5rem', color: 'var(--status-danger)' }}>{data.unread.length}</div>
          </div>
          <div>
            <div className="text-secondary text-sm">Read Rate</div>
            <div className="mono" style={{ fontSize: '1.5rem', color: 'var(--accent-primary)' }}>{readPct}%</div>
          </div>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
        <div className="surface p-6">
          <h4 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--status-success)', marginBottom: '1rem' }}>
            <CheckCircle size={18} /> Read By ({data.read.length})
          </h4>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', maxHeight: '400px', overflowY: 'auto' }}>
            {data.read.length === 0 ? (
              <span className="text-muted text-sm">No one has read this yet.</span>
            ) : (
              data.read.map(r => (
                <div key={r.user_id} style={{ display: 'flex', justifyContent: 'space-between', padding: '0.5rem', borderBottom: '1px solid var(--border-light)' }}>
                  <span>{r.user_name}</span>
                  <span className="text-muted text-sm">{new Date(r.read_at).toLocaleString()}</span>
                </div>
              ))
            )}
          </div>
        </div>

        <div className="surface p-6">
          <h4 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--status-danger)', marginBottom: '1rem' }}>
            <XCircle size={18} /> Unread By ({data.unread.length})
          </h4>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', maxHeight: '400px', overflowY: 'auto' }}>
            {data.unread.length === 0 ? (
              <span className="text-muted text-sm">Everyone has read this notice.</span>
            ) : (
              data.unread.map(r => (
                <div key={r.user_id} style={{ padding: '0.5rem', borderBottom: '1px solid var(--border-light)' }}>
                  <span>{r.user_name}</span>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
