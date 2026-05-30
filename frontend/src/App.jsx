import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import Login from './pages/Login';
import DashboardLayout from './components/layout/DashboardLayout';
import Dashboard from './pages/Dashboard';
import NoticeList from './pages/cms/NoticeList';
import NoticeForm from './pages/cms/NoticeForm';
import NoticeReadReceipts from './pages/cms/NoticeReadReceipts';
import DriverLayout from './components/driver/DriverLayout';
import DriverNotices from './pages/driver/DriverNotices';
import AvlsModule from './pages/avls/AvlsModule';
import LiveMapPage from './pages/avls/LiveMapPage';
import HistoryPage from './pages/avls/HistoryPage';
import DutyRoster from './pages/scheduling/DutyRoster';
import DutyForm from './pages/scheduling/DutyForm';
import DriverDuty from './pages/driver/DriverDuty';
import DriverPanic from './pages/driver/DriverPanic';
import IncidentList from './pages/ims/IncidentList';
import IncidentDetail from './pages/ims/IncidentDetail';

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          <Route path="/login" element={<Login />} />
          
          {/* Driver App Routes (Mobile PWA) */}
          <Route path="/driver" element={<DriverLayout />}>
            <Route index element={<DriverDuty />} />
            <Route path="notices" element={<DriverNotices />} />
            <Route path="panic" element={<DriverPanic />} />
          </Route>
          
          {/* Admin / Control / Manager Dashboard Routes */}
          <Route path="/" element={<DashboardLayout allowedRoles={['admin', 'control_operator', 'depot_manager']} />}>
            <Route index element={<Navigate to="/dashboard" replace />} />
            <Route path="dashboard" element={<Dashboard />} />
            
            {/* AVLS Routes */}
            <Route path="avls" element={<AvlsModule />}>
              <Route index element={<Navigate to="live" replace />} />
              <Route path="live" element={<LiveMapPage />} />
              <Route path="history" element={<HistoryPage />} />
            </Route>

            {/* Scheduling Routes */}
            <Route path="scheduling">
              <Route index element={<DutyRoster />} />
              <Route path="new" element={<DutyForm />} />
            </Route>

            {/* IMS Routes */}
            <Route path="ims">
              <Route index element={<IncidentList />} />
              <Route path=":id" element={<IncidentDetail />} />
            </Route>
            
            {/* CMS Routes */}
            <Route path="cms">
              <Route index element={<NoticeList />} />
              <Route path="new" element={<NoticeForm />} />
              <Route path=":id/receipts" element={<NoticeReadReceipts />} />
            </Route>
          </Route>
          
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
