import {
  BriefcaseBusiness,
  CheckCircle2,
  FileText,
  LayoutDashboard,
  Sparkles,
  UserCircle,
} from 'lucide-react';
import { NavLink } from 'react-router-dom';

const NAV_ITEMS = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/resumes', label: 'Resumes & Profile', icon: FileText },
  { to: '/jobs', label: 'Jobs & Matcher', icon: BriefcaseBusiness },
  { to: '/results', label: 'Match Results', icon: CheckCircle2 },
  { to: '/profile', label: 'Account', icon: UserCircle },
];

export default function Sidebar({ open, onClose }) {
  return (
    <aside className={`sidebar ${open ? 'open' : ''}`}>
      <div className="sidebar-brand">
        <div className="brand-icon">
          <Sparkles size={20} />
        </div>
        <div>
          <div className="brand-title">AI Resume Matcher</div>
          <div className="brand-sub">Intelligent Screening</div>
        </div>
      </div>

      <nav className="sidebar-nav">
        {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            onClick={onClose}
            className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
          >
            <Icon size={18} />
            <span>{label}</span>
          </NavLink>
        ))}
      </nav>
    </aside>
  );
}
