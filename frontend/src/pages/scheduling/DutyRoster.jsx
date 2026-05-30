import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api from '../../api/client';
import { useAuth } from '../../context/AuthContext';
import { Plus, Check, Clock } from 'lucide-react';
import './Scheduling.css';

export default function DutyRoster() {
  const [duties, setDuties] = useState([]);
  const [depots, setDepots] = useState([]);
  const [selectedDepot, setSelectedDepot] = useState('');
  
  const today = new Date().toISOString().split('T')[0];
  const [date, setDate] = useState(today);
  const [loading, setLoading] = useState(true);
  
  const { user } = useAuth();

  useEffect(() => {
    api.get('/depots').then(res => {
      setDepots(res.data);
      if (user?.depot_id) setSelectedDepot(user.depot_id);
    }).catch(console.error);
  }, [user]);

  useEffect(() => {
    fetchDuties();
  }, [date, selectedDepot]);

  const fetchDuties = async () => {
    try {
      setLoading(true);
      let url = `/duties?date=${date}`;
      if (selectedDepot) url += `&depot_id=${selectedDepot}`;
      const response = await api.get(url);
      setDuties(response.data);
    } catch (error) {
      console.error('Error fetching duties', error);
    } finally {
      setLoading(false);
    }
  };

  const publishDuties = async () => {
    if (!confirm('Publish all draft duties for this day? Drivers will be notified.')) return;
    
    try {
      // In a real app we might have a bulk publish endpoint, but here we'll just loop
      const drafts = duties.filter(d => d.status === 'draft');
      for (const duty of drafts) {
        await api.put(`/duties/${duty.id}`, { status: 'published' });
      }
      fetchDuties();
    } catch (error) {
      console.error('Failed to publish', error);
      alert('Failed to publish some duties');
    }
  };

  return (
    <div className="scheduling-page">
      <div className="page-header">
        <div>
          <h2>Duty Roster</h2>
          <p className="text-secondary">Manage vehicle assignments and driver schedules.</p>
        </div>
        <Link to="/scheduling/new" className="btn-primary flex-center gap-2">
          <Plus size={18} /> Assign Duty
        </Link>
      </div>

      <div className="surface p-4" style={{ marginBottom: '1.5rem', display: 'flex', gap: '1.5rem', alignItems: 'center' }}>
        <div className="form-group" style={{ margin: 0 }}>
          <label>Date</label>
          <input type="date" value={date} onChange={e => setDate(e.target.value)} />
        </div>
        <div className="form-group" style={{ margin: 0 }}>
          <label>Depot</label>
          <select value={selectedDepot} onChange={e => setSelectedDepot(e.target.value)}>
            <option value="">All Depots</option>
            {depots.map(d => (
              <option key={d.id} value={d.id}>{d.name}</option>
            ))}
          </select>
        </div>
        <div style={{ flex: 1, display: 'flex', justifyContent: 'flex-end' }}>
          {duties.some(d => d.status === 'draft') && (
            <button className="btn-secondary flex-center gap-2" onClick={publishDuties}>
              Publish Drafts
            </button>
          )}
        </div>
      </div>

      <div className="surface table-container">
        {loading ? (
          <div className="p-6 text-center text-muted">Loading roster...</div>
        ) : duties.length === 0 ? (
          <div className="p-6 text-center text-muted">No duties scheduled for this date.</div>
        ) : (
          <table className="data-table">
            <thead>
              <tr>
                <th>Vehicle</th>
                <th>Route</th>
                <th>Driver</th>
                <th>Time Window</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {duties.map(duty => (
                <tr key={duty.id}>
                  <td className="mono font-bold">{duty.vehicle?.reg_no}</td>
                  <td>{duty.route?.code} - {duty.route?.name}</td>
                  <td>{duty.driver?.full_name}</td>
                  <td className="mono">
                    {duty.start_time.substring(0, 5)} - {duty.end_time.substring(0, 5)}
                  </td>
                  <td>
                    {duty.status === 'draft' && <span className="status-badge bg-gray">Draft</span>}
                    {duty.status === 'published' && <span className="status-badge bg-blue"><Clock size={14}/> Published</span>}
                    {duty.status === 'acknowledged' && <span className="status-badge bg-green"><Check size={14}/> Acknowledged</span>}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
