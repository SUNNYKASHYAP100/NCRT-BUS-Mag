import { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { Navigate, useNavigate } from 'react-router-dom';
import { Bus, ShieldAlert, Map as MapIcon, CalendarClock } from 'lucide-react';
import './Login.css';

export default function Login() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('password'); // Defaulting for demo
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const { login, user } = useAuth();
  const navigate = useNavigate();

  // Redirect if already logged in
  if (user) {
    if (user.role === 'driver') return <Navigate to="/driver" replace />;
    return <Navigate to="/dashboard" replace />;
  }

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setIsLoading(true);
    
    try {
      await login(username, password);
      // Let the AuthContext update trigger the redirect via the check above,
      // or we can force it here just in case.
    } catch (err) {
      setError('Invalid username or password');
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="login-container">
      <div className="login-content">
        <div className="login-branding">
          <div className="logo-icon">
            <Bus size={48} />
          </div>
          <h1>NCRTC BMS</h1>
          <p>Feeder Bus Management System</p>
        </div>
        
        <div className="login-card surface">
          <form onSubmit={handleSubmit} className="login-form">
            <h2>System Access</h2>
            
            {error && <div className="error-message"><ShieldAlert size={16} /> {error}</div>}
            
            <div className="form-group">
              <label htmlFor="username">Username</label>
              <input 
                id="username"
                type="text" 
                value={username} 
                onChange={(e) => setUsername(e.target.value)} 
                required 
                placeholder="e.g. admin1 or driver1"
                autoComplete="username"
              />
            </div>
            
            <div className="form-group">
              <label htmlFor="password">Password</label>
              <input 
                id="password"
                type="password" 
                value={password} 
                onChange={(e) => setPassword(e.target.value)} 
                required 
                autoComplete="current-password"
              />
            </div>
            
            <button type="submit" className="btn-primary" disabled={isLoading}>
              {isLoading ? 'Authenticating...' : 'Login'}
            </button>
          </form>
          
          <div className="demo-credentials">
            <h4>Demo Credentials</h4>
            <ul>
              <li><strong>Admin:</strong> admin1</li>
              <li><strong>Control Room:</strong> control1</li>
              <li><strong>Manager:</strong> manager_nda37</li>
              <li><strong>Driver:</strong> driver1</li>
            </ul>
            <p className="note">Password is always "password"</p>
          </div>
        </div>
      </div>
      
      {/* Decorative background elements */}
      <div className="bg-glow blob-1"></div>
      <div className="bg-glow blob-2"></div>
    </div>
  );
}
