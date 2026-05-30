import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../../api/client';
import { ArrowLeft } from 'lucide-react';

export default function NoticeForm() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [depots, setDepots] = useState([]);
  
  const [formData, setFormData] = useState({
    title: '',
    body: '',
    target: 'all', // all, depot, role
    depot_id: '',
    role: '',
    require_ack: 0
  });

  useEffect(() => {
    // Fetch depots for the dropdown
    api.get('/depots').then(res => setDepots(res.data)).catch(console.error);
  }, []);

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? (checked ? 1 : 0) : value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      // Construct audience_json based on selections
      const audience = { target: formData.target };
      if (formData.target === 'depot') audience.depot_id = parseInt(formData.depot_id);
      if (formData.target === 'role') audience.role = formData.role;
      
      await api.post('/notices', {
        title: formData.title,
        body: formData.body,
        audience_json: JSON.stringify(audience),
        require_ack: formData.require_ack
      });
      
      navigate('/cms');
    } catch (error) {
      console.error('Failed to create notice', error);
      alert('Failed to create notice');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="notices-page">
      <div className="page-header">
        <div className="flex-center gap-2">
          <button onClick={() => navigate('/cms')} className="btn-secondary" style={{ padding: '0.5rem' }}>
            <ArrowLeft size={18} />
          </button>
          <h2>Create Notice</h2>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="surface p-6" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
        <div className="form-group">
          <label>Notice Title</label>
          <input 
            type="text" 
            name="title" 
            value={formData.title} 
            onChange={handleChange} 
            required 
            placeholder="e.g. New Safety Guidelines"
          />
        </div>
        
        <div className="form-group">
          <label>Message Body</label>
          <textarea 
            name="body" 
            value={formData.body} 
            onChange={handleChange} 
            required 
            rows="6"
            placeholder="Type your message here..."
          />
        </div>
        
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
          <div className="form-group">
            <label>Target Audience</label>
            <select name="target" value={formData.target} onChange={handleChange}>
              <option value="all">All Staff</option>
              <option value="role">Specific Role</option>
              <option value="depot">Specific Depot</option>
            </select>
          </div>
          
          {formData.target === 'role' && (
            <div className="form-group">
              <label>Select Role</label>
              <select name="role" value={formData.role} onChange={handleChange} required>
                <option value="">-- Select Role --</option>
                <option value="driver">Drivers</option>
                <option value="conductor">Conductors</option>
                <option value="depot_manager">Depot Managers</option>
              </select>
            </div>
          )}
          
          {formData.target === 'depot' && (
            <div className="form-group">
              <label>Select Depot</label>
              <select name="depot_id" value={formData.depot_id} onChange={handleChange} required>
                <option value="">-- Select Depot --</option>
                {depots.map(d => (
                  <option key={d.id} value={d.id}>{d.name}</option>
                ))}
              </select>
            </div>
          )}
        </div>
        
        <div className="form-group" style={{ flexDirection: 'row', alignItems: 'center', gap: '0.5rem' }}>
          <input 
            type="checkbox" 
            id="require_ack" 
            name="require_ack" 
            checked={formData.require_ack === 1} 
            onChange={handleChange}
            style={{ width: 'auto' }}
          />
          <label htmlFor="require_ack" style={{ cursor: 'pointer' }}>Require recipients to explicitly acknowledge reading this notice</label>
        </div>
        
        <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '1rem', marginTop: '1rem' }}>
          <button type="button" onClick={() => navigate('/cms')} className="btn-secondary">Cancel</button>
          <button type="submit" className="btn-primary" disabled={loading}>
            {loading ? 'Publishing...' : 'Publish Notice'}
          </button>
        </div>
      </form>
    </div>
  );
}
