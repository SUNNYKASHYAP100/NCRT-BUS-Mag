import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../../api/client';
import { ArrowLeft } from 'lucide-react';
import './Scheduling.css';

export default function DutyForm() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  
  const [depots, setDepots] = useState([]);
  const [vehicles, setVehicles] = useState([]);
  const [drivers, setDrivers] = useState([]);
  const [routes, setRoutes] = useState([]);
  
  const today = new Date().toISOString().split('T')[0];
  
  const [formData, setFormData] = useState({
    date: today,
    depot_id: '',
    vehicle_id: '',
    driver_id: '',
    route_id: '',
    start_time: '06:00',
    end_time: '14:00',
    status: 'draft'
  });

  useEffect(() => {
    api.get('/depots').then(res => setDepots(res.data)).catch(console.error);
  }, []);

  useEffect(() => {
    if (formData.depot_id) {
      const fetchDepotResources = async () => {
        try {
          const [vRes, uRes, rRes] = await Promise.all([
            api.get(`/vehicles?depot_id=${formData.depot_id}`),
            api.get(`/users?depot_id=${formData.depot_id}&role=driver`),
            api.get('/routes') // we filter routes by depot client-side or assume they all are global for simplicity, but ideally filter
          ]);
          setVehicles(vRes.data);
          setDrivers(uRes.data);
          setRoutes(rRes.data.filter(r => r.depot_id === parseInt(formData.depot_id)));
        } catch (error) {
          console.error("Failed to load depot resources", error);
        }
      };
      fetchDepotResources();
    } else {
      setVehicles([]);
      setDrivers([]);
      setRoutes([]);
    }
  }, [formData.depot_id]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      await api.post('/duties', {
        date: formData.date,
        depot_id: parseInt(formData.depot_id),
        vehicle_id: parseInt(formData.vehicle_id),
        driver_id: parseInt(formData.driver_id),
        route_id: parseInt(formData.route_id),
        start_time: formData.start_time,
        end_time: formData.end_time,
        status: formData.status
      });
      navigate('/scheduling');
    } catch (error) {
      console.error('Failed to create duty', error);
      alert('Failed to assign duty');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="scheduling-page">
      <div className="page-header">
        <div className="flex-center gap-2">
          <button onClick={() => navigate('/scheduling')} className="btn-secondary" style={{ padding: '0.5rem' }}>
            <ArrowLeft size={18} />
          </button>
          <h2>Assign Duty</h2>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="surface p-6" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', maxWidth: '800px' }}>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
          <div className="form-group">
            <label>Date</label>
            <input type="date" name="date" value={formData.date} onChange={handleChange} required />
          </div>
          
          <div className="form-group">
            <label>Depot</label>
            <select name="depot_id" value={formData.depot_id} onChange={handleChange} required>
              <option value="">-- Select Depot --</option>
              {depots.map(d => (
                <option key={d.id} value={d.id}>{d.name}</option>
              ))}
            </select>
          </div>
        </div>

        {formData.depot_id && (
          <>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '1.5rem' }}>
              <div className="form-group">
                <label>Vehicle</label>
                <select name="vehicle_id" value={formData.vehicle_id} onChange={handleChange} required>
                  <option value="">-- Select Vehicle --</option>
                  {vehicles.map(v => (
                    <option key={v.id} value={v.id}>{v.reg_no}</option>
                  ))}
                </select>
              </div>
              
              <div className="form-group">
                <label>Driver</label>
                <select name="driver_id" value={formData.driver_id} onChange={handleChange} required>
                  <option value="">-- Select Driver --</option>
                  {drivers.map(d => (
                    <option key={d.id} value={d.id}>{d.full_name}</option>
                  ))}
                </select>
              </div>
              
              <div className="form-group">
                <label>Route</label>
                <select name="route_id" value={formData.route_id} onChange={handleChange} required>
                  <option value="">-- Select Route --</option>
                  {routes.map(r => (
                    <option key={d.id} value={r.id}>{r.code} - {r.name}</option>
                  ))}
                </select>
              </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '1.5rem' }}>
              <div className="form-group">
                <label>Start Time</label>
                <input type="time" name="start_time" value={formData.start_time} onChange={handleChange} required />
              </div>
              
              <div className="form-group">
                <label>End Time</label>
                <input type="time" name="end_time" value={formData.end_time} onChange={handleChange} required />
              </div>

              <div className="form-group">
                <label>Status</label>
                <select name="status" value={formData.status} onChange={handleChange} required>
                  <option value="draft">Draft (Hidden from driver)</option>
                  <option value="published">Published (Visible to driver)</option>
                </select>
              </div>
            </div>
          </>
        )}

        <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '1rem', marginTop: '1rem' }}>
          <button type="button" onClick={() => navigate('/scheduling')} className="btn-secondary">Cancel</button>
          <button type="submit" className="btn-primary" disabled={loading || !formData.depot_id}>
            {loading ? 'Saving...' : 'Save Assignment'}
          </button>
        </div>
      </form>
    </div>
  );
}
