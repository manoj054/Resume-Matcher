import { ArrowRight, Award, BriefcaseBusiness, CheckCircle2, FileText, Sparkles, XCircle } from 'lucide-react';
import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { matchingService } from '../services/matchingService';
import { formatDate } from '../utils/validators';

export default function Dashboard() {
  const [stats, setStats] = useState(null);

  useEffect(() => { matchingService.getDashboard().then(setStats).catch(() => setStats({})); }, []);
  if (!stats) return <div className="empty-state"><span className="spinner spinner-dark" /></div>;

  const cards = [
    ['Uploaded Resumes', stats.total_resumes ?? 0, `${stats.total_skills ?? 0} skills`, FileText, 'indigo'],
    ['Total Experience', `${stats.total_years_experience ?? 0}y`, `${stats.total_experiences ?? 0} roles`, BriefcaseBusiness, 'amber'],
    ['Accepted', stats.accepted_count ?? 0, 'Score ≥ 75%', CheckCircle2, 'emerald'],
    ['Rejected', stats.rejected_count ?? 0, `Best: ${stats.best_score ?? 0}%`, XCircle, 'rose'],
  ];

  return (
    <div className="stack-lg">
      <div className="card" style={{ background: 'linear-gradient(135deg,#1e1b4b,#4338ca)', color: '#fff', border: 'none' }}>
        <div className="row-between" style={{ flexWrap: 'wrap' }}>
          <div>
            <div className="row" style={{ marginBottom: 6, color: '#c7d2fe', fontSize: 12.5, fontWeight: 600 }}><Sparkles size={16} />AI SCREENING ENGINE</div>
            <h2 style={{ fontSize: 22, fontWeight: 800 }}>Instant Resume-to-Job Matching</h2>
            <p style={{ color: '#e0e7ff', fontSize: 13.5, marginTop: 4 }}>Experience is <strong>main priority (50%)</strong>. Meeting required experience and scoring <strong>≥ {stats.acceptance_threshold ?? 75}%</strong> yields <strong>ACCEPTED</strong>; otherwise <strong>REJECTED</strong>.</p>
          </div>
          <div className="row">
            <Link to="/resumes" className="btn btn-secondary">Upload Resume</Link>
            <Link to="/jobs" className="btn" style={{ background: '#fff', color: '#312e81' }}>Run AI Match <ArrowRight size={15} /></Link>
          </div>
        </div>
      </div>

      <div className="grid-4">
        {cards.map(([label, value, hint, Icon, tone]) => (
          <div key={label} className="stat-card">
            <div>
              <div className="stat-label">{label}</div>
              <div className="stat-value">{value}</div>
              <div className="form-hint">{hint}</div>
            </div>
            <div className={`stat-icon ${tone}`}><Icon size={19} /></div>
          </div>
        ))}
      </div>

      <div className="card">
        <div className="card-header">
          <div><h3 className="card-title">Recent Matches</h3><p className="card-subtitle">Average score: {stats.average_score ?? 0}%</p></div>
          <Link to="/results" className="btn btn-secondary btn-sm">View All</Link>
        </div>
        {!stats.recent_matches?.length ? (
          <div className="empty-state"><Award size={32} color="#94a3b8" /><h3>No evaluations yet</h3><p>Upload a resume and run your first match.</p></div>
        ) : (
          <div className="table-wrap">
            <table>
              <thead><tr><th>Job</th><th>Resume</th><th>Experience</th><th>Score</th><th>Decision</th><th>Date</th></tr></thead>
              <tbody>
                {stats.recent_matches.map((m) => (
                  <tr key={m.id}>
                    <td><strong>{m.job_title}</strong>{m.company_name && <div className="form-hint">{m.company_name}</div>}</td>
                    <td>{m.resume_title}</td>
                    <td style={{ color: m.experience_met === false ? 'var(--err)' : 'inherit', fontWeight: 600 }}>
                      {Number(m.candidate_years_experience || 0).toFixed(2).replace(/\.?0+$/, '')} / {Number(m.required_years_experience || 0).toFixed(2).replace(/\.?0+$/, '')}y
                    </td>
                    <td><strong>{m.match_score.toFixed(1)}%</strong></td>
                    <td><span className={`badge ${m.decision === 'ACCEPTED' ? 'badge-accepted' : 'badge-rejected'}`}>{m.decision}</span></td>
                    <td className="form-hint">{formatDate(m.created_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
