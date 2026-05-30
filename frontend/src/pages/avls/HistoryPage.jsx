import { useState, useEffect } from 'react';
import { MapContainer, TileLayer, Polyline, useMap } from 'react-leaflet';
import api from '../../api/client';
import 'leaflet/dist/leaflet.css';
import './Map.css';

function BoundsFitter({ bounds }) {
  const map = useMap();
  useEffect(() => {
    if (bounds && bounds.length > 0) {
      map.fitBounds(bounds, { padding: [50, 50] });
    }
  }, [bounds, map]);
  return null;
}

export default function HistoryPage() {
  const [vehicles, setVehicles] = useState([]);
  const [selectedVehicle, setSelectedVehicle] = useState('');
  
  const today = new Date();
  const yesterday = new Date(today);
  yesterday.setDate(yesterday.getDate() - 1);
  const defaultDate = yesterday.toISOString().split('T')[0]; // Format YYYY-MM-DD
  
  const [date, setDate] = useState(defaultDate);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  
  const center = [28.6139, 77.2090]; // Default New Delhi

  useEffect(() => {
    // Fetch all vehicles for dropdown
    api.get('/vehicles').then(res => setVehicles(res.data)).catch(console.error);
  }, []);

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!selectedVehicle || !date) return;
    
    setLoading(true);
    setHistory([]);
    try {
      const response = await api.get(`/gps/vehicle/${selectedVehicle}/history?date=${date}`);
      setHistory(response.data);
    } catch (error) {
      console.error('Error fetching history', error);
      alert('Error fetching history');
    } finally {
      setLoading(false);
    }
  };

  const path = history.map(p => [p.lat, p.lng]);

  return (
    <div className="map-page-container">
      <div className="map-controls surface" style={{ flexWrap: 'wrap', gap: '1rem' }}>
        <form onSubmit={handleSearch} className="filter-group" style={{ flex: 1 }}>
          <label>Vehicle:</label>
          <select 
            value={selectedVehicle} 
            onChange={e => setSelectedVehicle(e.target.value)}
            required
            style={{ width: '200px' }}
          >
            <option value="">Select Vehicle</option>
            {vehicles.map(v => (
              <option key={v.id} value={v.id}>{v.reg_no}</option>
            ))}
          </select>
          
          <label style={{ marginLeft: '1rem' }}>Date:</label>
          <input 
            type="date" 
            value={date} 
            onChange={e => setDate(e.target.value)} 
            required
            max={new Date().toISOString().split('T')[0]} 
          />
          
          <button type="submit" className="btn-primary" style={{ marginLeft: '1rem' }} disabled={loading}>
            {loading ? 'Loading...' : 'Show Path'}
          </button>
        </form>
        
        {history.length > 0 && (
          <div className="map-stats text-sm">
            <span>{history.length} pings recorded</span>
          </div>
        )}
      </div>

      <div className="map-wrapper">
        <MapContainer center={center} zoom={11} className="leaflet-full-height">
          <TileLayer
            attribution='&copy; <a href="https://carto.com/">CartoDB</a>'
            url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
          />
          
          {path.length > 0 && (
            <>
              <Polyline positions={path} color="#3b82f6" weight={4} opacity={0.8} />
              <BoundsFitter bounds={path} />
            </>
          )}
        </MapContainer>
        
        {history.length === 0 && !loading && selectedVehicle && (
          <div className="surface" style={{
            position: 'absolute', top: '2rem', left: '50%', transform: 'translateX(-50%)',
            padding: '1rem 2rem', zIndex: 1000, borderRadius: 'var(--radius-lg)'
          }}>
            No GPS data found for this vehicle on selected date.
          </div>
        )}
      </div>
    </div>
  );
}
