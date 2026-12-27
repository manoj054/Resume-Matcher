import { useState } from 'react';
import { Navigate, Route, Routes, useLocation } from 'react-router-dom';
import Navbar from './components/Navbar';
import ProtectedRoute from './components/ProtectedRoute';
import Sidebar from './components/Sidebar';
import Dashboard from './pages/Dashboard';
import JobDescription from './pages/JobDescription';
import Login from './pages/Login';
import MatchingResults from './pages/MatchingResults';
import Profile from './pages/Profile';
import Register from './pages/Register';
import ResumeManagement from './pages/ResumeManagement';

const TITLES = {
  '/dashboard': 'Dashboard Overview',
  '/resumes': 'Resume, Skills & Experience',
  '/jobs': 'Job Descriptions & AI Matcher',
  '/results': 'Matching Results',
  '/profile': 'Account Profile',
};

const PRIVATE_ROUTES = [
  ['/dashboard', Dashboard],
  ['/resumes', ResumeManagement],
  ['/jobs', JobDescription],
  ['/results', MatchingResults],
  ['/profile', Profile],
];

function Shell({ children }) {
  const [open, setOpen] = useState(false);
  const { pathname } = useLocation();
  return (
    <div className="app-shell">
      <div className={`sidebar-backdrop ${open ? 'open' : ''}`} onClick={() => setOpen(false)} />
      <Sidebar open={open} onClose={() => setOpen(false)} />
      <div className="main-area">
        <Navbar title={TITLES[pathname] || 'AI Resume Matcher'} onMenuClick={() => setOpen((o) => !o)} />
        <main className="page-content">{children}</main>
      </div>
    </div>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      {PRIVATE_ROUTES.map(([path, Page]) => (
        <Route key={path} path={path} element={<ProtectedRoute><Shell><Page /></Shell></ProtectedRoute>} />
      ))}
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  );
}
