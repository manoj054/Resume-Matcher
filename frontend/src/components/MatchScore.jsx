import { AlertCircle, AlertTriangle, Briefcase, CheckCircle2, Lightbulb, XCircle } from 'lucide-react';

function Gauge({ score, accepted }) {
  const val = Math.max(0, Math.min(100, Number(score) || 0));
  const c = 2 * Math.PI * 54;
  const color = accepted ? '#059669' : '#dc2626';
  return (
    <div style={{ position: 'relative', width: 132, height: 132, flexShrink: 0 }}>
      <svg width="132" height="132" viewBox="0 0 132 132">
        <circle cx="66" cy="66" r="54" fill="none" stroke="rgba(255,255,255,.75)" strokeWidth="11" />
        <circle cx="66" cy="66" r="54" fill="none" stroke={color} strokeWidth="11" strokeLinecap="round" strokeDasharray={c} strokeDashoffset={c - (val / 100) * c} transform="rotate(-90 66 66)" style={{ transition: 'stroke-dashoffset .5s' }} />
      </svg>
      <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
        <span style={{ fontSize: 26, fontWeight: 800, color }}>{val.toFixed(1)}%</span>
        <span style={{ fontSize: 10, fontWeight: 700, color: '#475569' }}>MATCH</span>
      </div>
    </div>
  );
}

const Bar = ({ label, value, color }) => (
  <div className="stack-sm" style={{ gap: 4 }}>
    <div className="row-between" style={{ fontSize: 13 }}>
      <strong>{label}</strong>
      <strong style={{ color }}>{Number(value).toFixed(1)}%</strong>
    </div>
    <div className="progress-track">
      <div className="progress-fill" style={{ width: `${Math.min(100, Math.max(0, value))}%`, background: color }} />
    </div>
  </div>
);

const fmtYears = (y) => `${Number(y || 0).toFixed(2).replace(/\.?0+$/, '')} yr(s)`;

export default function MatchScore({ result }) {
  if (!result) return null;
  const ok = result.decision === 'ACCEPTED';
  const expMet = result.experience_met !== false;

  return (
    <div className="stack-md">
      <div className={`decision-banner ${ok ? 'accepted' : 'rejected'}`}>
        <div style={{ flex: 1, minWidth: 220 }}>
          <div className="row" style={{ marginBottom: 6 }}>
            {ok ? <CheckCircle2 size={26} color="#047857" /> : <XCircle size={26} color="#b91c1c" />}
            <span className={`decision-label ${ok ? 'accepted' : 'rejected'}`}>{result.decision}</span>
            {!expMet && <span className="badge badge-rejected">Experience Error</span>}
          </div>
          <div style={{ fontWeight: 700 }}>{result.job_title}{result.company_name ? ` • ${result.company_name}` : ''}</div>
          <div className="form-hint">
            Resume: <strong>{result.resume_title}</strong> • Threshold: {result.threshold_used}% • Experience: <strong>{fmtYears(result.candidate_years_experience)}</strong> / {fmtYears(result.required_years_experience)}
          </div>
          <p style={{ fontSize: 13.5, marginTop: 8 }}>{result.explanation}</p>
        </div>
        <Gauge score={result.match_score} accepted={ok} />
      </div>

      {!expMet && result.rejection_reason && (
        <div className="alert alert-error">
          <AlertCircle size={18} />
          <div>
            <strong>Rejected Due to Insufficient Experience</strong>
            <div style={{ marginTop: 2 }}>{result.rejection_reason}</div>
          </div>
        </div>
      )}

      <div className="card stack-md">
        <Bar label="Experience Fit — Main Priority (50%)" value={result.experience_score} color="#0284c7" />
        <Bar label="Skills Alignment (35%)" value={result.skill_score} color="#4f46e5" />
        <Bar label="Semantic Similarity (15%)" value={result.semantic_score} color="#7c3aed" />
        <p className="form-hint"><strong>Experience Analysis:</strong> {result.experience_analysis}</p>
      </div>

      <div className="card stack-sm">
        <div className="row-between" style={{ flexWrap: 'wrap' }}>
          <div className="row"><Briefcase size={17} color="#0284c7" /><strong>Experience Details</strong></div>
          <span className={`badge ${expMet ? 'badge-accepted' : 'badge-rejected'}`}>
            {fmtYears(result.candidate_years_experience)} / {fmtYears(result.required_years_experience)} required ({expMet ? 'Met' : 'Not Met'})
          </span>
        </div>
        {result.candidate_experiences?.length > 0 ? (
          <div className="stack-sm">
            {result.candidate_experiences.map((exp, idx) => (
              <div key={idx} className="item-box" style={{ padding: '10px 14px' }}>
                <div className="row-between">
                  <div>
                    <strong>{exp.job_role}</strong> <span className="form-hint">at {exp.company_name}</span>
                  </div>
                  <div className="row">
                    <span className="badge badge-primary">{fmtYears(exp.years_of_experience)}</span>
                    {exp.is_current && <span className="badge badge-accepted">Current</span>}
                  </div>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p className="form-hint">No experience entries logged yet. Add decimal experience values (e.g., 1.5, 2.25) on Resumes &amp; Profile.</p>
        )}
      </div>

      <div className="grid-2">
        <div className="card stack-sm">
          <div className="row"><CheckCircle2 size={17} color="#059669" /><strong>Matched Skills ({result.matched_skills.length})</strong></div>
          <div className="row-wrap">{result.matched_skills.length ? result.matched_skills.map((s) => <span key={s} className="badge badge-accepted">{s}</span>) : <span className="form-hint">None</span>}</div>
          {result.partial_skills?.length > 0 && (
            <>
              <div className="row" style={{ marginTop: 8 }}><AlertTriangle size={15} color="#d97706" /><strong style={{ fontSize: 13 }}>Related ({result.partial_skills.length})</strong></div>
              <div className="row-wrap">{result.partial_skills.map((s) => <span key={s} className="badge badge-partial">{s}</span>)}</div>
            </>
          )}
        </div>
        <div className="card stack-sm">
          <div className="row"><XCircle size={17} color="#dc2626" /><strong>Missing Skills ({result.missing_skills.length})</strong></div>
          <div className="row-wrap">{result.missing_skills.length ? result.missing_skills.map((s) => <span key={s} className="badge badge-rejected">{s}</span>) : <span className="form-hint" style={{ color: '#059669' }}>All required skills matched!</span>}</div>
        </div>
      </div>

      {result.recommendations?.length > 0 && (
        <div className="card stack-sm">
          <div className="row"><Lightbulb size={17} color="#d97706" /><strong>AI Recommendations</strong></div>
          <ul style={{ paddingLeft: 18, fontSize: 13.5 }} className="stack-sm">{result.recommendations.map((r, i) => <li key={i}>{r}</li>)}</ul>
        </div>
      )}
    </div>
  );
}
