import { useState, useEffect, useRef } from 'react';
import { MapContainer, TileLayer, Marker, Popup, Polyline, useMap } from 'react-leaflet';
import L from 'leaflet';
import api from '../../api/client';
import { Activity, Navigation, X } from 'lucide-react';
import 'leaflet/dist/leaflet.css';
import './Map.css';

// Fix leaflet default icon issue with vite
import icon from 'leaflet/dist/images/marker-icon.png';
import iconShadow from 'leaflet/dist/images/marker-shadow.png';
let DefaultIcon = L.icon({
    iconUrl: icon,
    shadowUrl: iconShadow,
    iconSize: [25, 41],
    iconAnchor: [12, 41]
});
L.Marker.prototype.options.icon = DefaultIcon;

// Custom icons based on status
const createVehicleIcon = (status) => {
  const color = status === 'active' ? '#10b981' : (status === 'maintenance' ? '#f59e0b' : '#64748b');
  return L.divIcon({
    className: 'custom-vehicle-marker',
    html: `<div style="background-color: ${color}; width: 16px; height: 16px; border-radius: 50%; border: 2px solid white; box-shadow: 0 0 10px ${color}"></div>`,
    iconSize: [20, 20],
    iconAnchor: [10, 10]
  });
};

function ChangeMapView({ coords }) {
  const map = useMap();
  useEffect(() => {
    if (coords) map.setView(coords, 14);
  }, [coords, map]);
  return null;
}

export default function LiveMapPage() {
  const [vehicles, setVehicles] = useState([]);
  const [depots, setDepots] = useState([]);
  const [selectedDepot, setSelectedDepot] = useState('');
  const [selectedVehicle, setSelectedVehicle] = useState(null);
  const [trail, setTrail] = useState([]);
  const [loading, setLoading] = useState(true);
  
  // NCR bounding box approx center
  const center = [28.6139, 77.2090]; // New Delhi

  useEffect(() => {
    // Fetch initial setup data
    api.get('/depots').then(res => setDepots(res.data)).catch(console.error);
    fetchLivePositions();

    // Poll every 5 seconds
    const interval = setInterval(fetchLivePositions, 5000);
    return () => clearInterval(interval);
  }, [selectedDepot]);

  useEffect(() => {
    if (selectedVehicle) {
      fetchTrail(selectedVehicle.vehicle_id);
    }
  }, [selectedVehicle]);

  const fetchLivePositions = async () => {
    try {
      const url = selectedDepot ? `/gps/live?depot_id=${selectedDepot}` : '/gps/live';
      const response = await api.get(url);
      setVehicles(response.data);
      
      // Update selected vehicle data if it's currently selected
      if (selectedVehicle) {
        const updated = response.data.find(v => v.vehicle_id === selectedVehicle.vehicle_id);
        if (updated) setSelectedVehicle(updated);
      }
    } catch (error) {
      console.error('Error fetching live positions', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchTrail = async (vehicleId) => {
    try {
      const response = await api.get(`/gps/vehicle/${vehicleId}/trail`);
      setTrail(response.data.map(p => [p.lat, p.lng]));
    } catch (error) {
      console.error('Error fetching trail', error);
    }
  };

  return (
    <div className="map-page-container">
      <div className="map-controls surface">
        <div className="filter-group">
          <label>Filter by Depot:</label>
          <select value={selectedDepot} onChange={e => setSelectedDepot(e.target.value)}>
            <option value="">All Depots</option>
            {depots.map(d => (
              <option key={d.id} value={d.id}>{d.name}</option>
            ))}
          </select>
        </div>
        <div className="map-stats">
          <Activity size={16} color="var(--status-success)" />
          <span>{vehicles.length} Active Vehicles</span>
        </div>
      </div>

      <div className="map-wrapper">
        <MapContainer center={center} zoom={11} className="leaflet-full-height">
          <TileLayer
            attribution='&copy; <a href="https://carto.com/">CartoDB</a>'
            url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
          />
          
          {vehicles.map((v) => (
            <Marker 
              key={v.vehicle_id} 
              position={[v.lat, v.lng]}
              icon={createVehicleIcon('active')}
              eventHandlers={{
                click: () => {
                  setSelectedVehicle(v);
                },
              }}
            >
              <Popup className="vehicle-popup">
                <strong>{v.reg_no}</strong><br/>
                Speed: {Math.round(v.speed_kmh)} km/h<br/>
                <button className="btn-primary text-sm mt-2" onClick={() => setSelectedVehicle(v)}>
                  View Details
                </button>
              </Popup>
            </Marker>
          ))}

          {selectedVehicle && trail.length > 0 && (
            <>
              <Polyline positions={trail} color="var(--accent-primary)" weight={3} opacity={0.7} />
              <ChangeMapView coords={[selectedVehicle.lat, selectedVehicle.lng]} />
            </>
          )}
        </MapContainer>

        {/* Side Panel for Selected Vehicle */}
        {selectedVehicle && (
          <div className="vehicle-side-panel surface">
            <button className="close-btn" onClick={() => { setSelectedVehicle(null); setTrail([]); }}>
              <X size={20} />
            </button>
            
            <div className="panel-header">
              <h3>{selectedVehicle.reg_no}</h3>
              <span className="badge">Active</span>
            </div>
            
            <div className="panel-body">
              <div className="info-row">
                <span className="info-label">Speed</span>
                <span className="info-value mono">{Math.round(selectedVehicle.speed_kmh)} km/h</span>
              </div>
              <div className="info-row">
                <span className="info-label">Last Ping</span>
                <span className="info-value mono">
                  {new Date(selectedVehicle.ts).toLocaleTimeString()}
                </span>
              </div>
              <div className="info-row">
                <span className="info-label">Driver</span>
                <span className="info-value">{selectedVehicle.driver_name || 'Unassigned'}</span>
              </div>
              <div className="info-row">
                <span className="info-label">Route</span>
                <span className="info-value">{selectedVehicle.route_name || 'N/A'}</span>
              </div>
              
              <div className="trail-info">
                <Navigation size={16} />
                <span>Showing last 30 minutes of history</span>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
