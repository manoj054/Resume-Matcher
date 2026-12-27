import { CheckCircle2, Trash2, XCircle } from 'lucide-react';
import { useEffect, useState } from 'react';
import MatchScore from '../components/MatchScore';
import { matchingService } from '../services/matchingService';
import { formatDate } from '../utils/validators';

export default function MatchingResults() {
  const [results, setResults] = useState([]);
  const [selected, setSelected] = useState(null);
  const [filter, setFilter] = useState('ALL');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    matchingService.listResults().then((data) => { setResults(data); setSelected(data[0] || null); }).finally(() => setLoading(false));
  }, []);

  const remove = async (id) => {
    await matchingService.deleteResult(id);
    const next = results.filter((r) => r.id !== id);
    setResults(next);
    if (selected?.id === id) setSelected(next[0] || null);
  };

  const filtered = results.filter((r) => filter === 'ALL' || r.decision === filter);
  if (loading) return <div className="empty-state"><span className="spinner spinner-dark" /></div>;

  return (
    <div className="stack-lg">
      <div className="row-between" style={{ flexWrap: 'wrap' }}>
        <h3 className="card-title">Screening History ({results.length})</h3>
        <div className="row">{['ALL', 'ACCEPTED', 'REJECTED'].map((k) => <button key={k} className={`btn btn-sm ${filter === k ? 'btn-primary' : 'btn-secondary'}`} onClick={() => setFilter(k)}>{k}</button>)}</div>
      </div>

      {!filtered.length ? <div className="card empty-state"><h3>No matching results</h3><p>Run an AI match to view ACCEPTED / REJECTED evaluations.</p></div> : (
        <div className="grid-2" style={{ gridTemplateColumns: 'minmax(260px,.9fr) minmax(0,1.6fr)', alignItems: 'start' }}>
          <div className="card stack-sm" style={{ padding: 12 }}>
            {filtered.map((item) => {
              const ok = item.decision === 'ACCEPTED';
              return (
                <div key={item.id} onClick={() => setSelected(item)} className={`item-box ${selected?.id === item.id ? 'primary' : ''}`} style={{ cursor: 'pointer', borderColor: selected?.id === item.id ? 'var(--primary)' : undefined }}>
                  <div className="row-between">
                    <strong style={{ fontSize: 14 }}>{item.job_title}</strong>
                    <span className={`badge ${ok ? 'badge-accepted' : 'badge-rejected'}`}>{ok ? <CheckCircle2 size={12} /> : <XCircle size={12} />}{item.decision}</span>
                  </div>
                  <div className="form-hint" style={{ marginTop: 4 }}>
                    {item.resume_title} • Exp: {Number(item.candidate_years_experience || 0).toFixed(2).replace(/\.?0+$/, '')}/{Number(item.required_years_experience || 0).toFixed(2).replace(/\.?0+$/, '')}y
                    {item.experience_met === false ? ' • Exp Low' : ''} • {formatDate(item.created_at)}
                  </div>
                  <div className="row-between" style={{ marginTop: 8 }}>
                    <strong style={{ fontSize: 18, color: ok ? 'var(--ok)' : 'var(--err)' }}>{item.match_score.toFixed(1)}%</strong>
                    <button className="btn btn-danger btn-sm" onClick={(e) => { e.stopPropagation(); remove(item.id); }}><Trash2 size={13} /></button>
                  </div>
                </div>
              );
            })}
          </div>
          {selected && <MatchScore result={selected} />}
        </div>
      )}
    </div>
  );
}
