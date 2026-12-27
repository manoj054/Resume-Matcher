import { AlertCircle, Play, Plus, Sparkles, Trash2 } from 'lucide-react';
import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import MatchScore from '../components/MatchScore';
import { matchingService } from '../services/matchingService';
import { resumeService } from '../services/resumeService';
import { extractErrorMessage, parseSkillsInput } from '../utils/validators';

const EMPTY = { title: '', company_name: '', description: '', required_skills: '', preferred_skills: '', min_years_experience: '2' };

export default function JobDescription() {
  const [resumes, setResumes] = useState([]);
  const [jobs, setJobs] = useState([]);
  const [resumeId, setResumeId] = useState('');
  const [form, setForm] = useState(EMPTY);
  const [result, setResult] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const load = useCallback(async () => {
    const [r, j] = await Promise.all([resumeService.listResumes(), matchingService.listJobs()]);
    setResumes(r); setJobs(j);
    if (!resumeId && r.length) setResumeId(String((r.find((x) => x.is_primary) || r[0]).id));
  }, [resumeId]);

  useEffect(() => { load(); }, [load]);

  const toJobPayload = () => ({
    title: form.title.trim(), company_name: form.company_name.trim(), description: form.description.trim(),
    required_skills: parseSkillsInput(form.required_skills), preferred_skills: parseSkillsInput(form.preferred_skills),
    min_years_experience: Number(form.min_years_experience || 0),
  });

  const runAction = async (fn) => {
    setError(''); setBusy(true);
    try { await fn(); }
    catch (err) { setError(extractErrorMessage(err)); }
    finally { setBusy(false); }
  };

  const quickMatch = (e) => {
    e.preventDefault();
    if (!resumeId) return setError('Upload a resume first.');
    runAction(async () => {
      const p = toJobPayload();
      const match = await matchingService.quickAnalyze({
        resume_id: Number(resumeId), job_title: p.title, company_name: p.company_name, job_description: p.description,
        required_skills: p.required_skills, preferred_skills: p.preferred_skills, min_years_experience: p.min_years_experience,
      });
      setResult(match); await load();
    });
  };

  const saveOnly = () => runAction(async () => { await matchingService.createJob(toJobPayload()); setForm(EMPTY); await load(); });
  const matchSaved = (id) => runAction(async () => { setResult(await matchingService.analyzeMatch(resumeId, id)); });

  return (
    <div className="stack-lg">
      {!resumes.length && <div className="alert alert-warning"><AlertCircle size={17} /><span>No resume found. <Link to="/resumes"><strong>Upload a PDF/DOCX resume</strong></Link> first.</span></div>}
      {error && <div className="alert alert-error"><AlertCircle size={17} /><span>{error}</span></div>}

      <div className="card">
        <h3 className="card-title" style={{ marginBottom: 12 }}>Job Description & AI Match</h3>
        <form onSubmit={quickMatch} className="stack-md">
          <div className="grid-3">
            <div className="field"><label>Resume</label><select className="select" value={resumeId} onChange={(e) => setResumeId(e.target.value)}>{resumes.map((r) => <option key={r.id} value={r.id}>{r.title} ({r.file_type.toUpperCase()})</option>)}</select></div>
            <div className="field"><label>Job Title</label><input className="input" placeholder="Full Stack Python Engineer" value={form.title} onChange={set('title')} required /></div>
            <div className="field"><label>Company</label><input className="input" placeholder="Acme Tech" value={form.company_name} onChange={set('company_name')} /></div>
          </div>
          <div className="field"><label>Job Description</label><textarea className="textarea" placeholder="Paste job description and requirements..." value={form.description} onChange={set('description')} required /></div>
          <div className="grid-3">
            <div className="field"><label>Required Skills (comma-separated)</label><input className="input" placeholder="Python, FastAPI, PostgreSQL" value={form.required_skills} onChange={set('required_skills')} /></div>
            <div className="field"><label>Preferred Skills</label><input className="input" placeholder="Docker, AWS" value={form.preferred_skills} onChange={set('preferred_skills')} /></div>
            <div className="field"><label>Min Years Experience (decimals allowed)</label><input className="input" type="number" min="0" max="40" step="0.01" placeholder="e.g., 2.5" value={form.min_years_experience} onChange={set('min_years_experience')} /></div>
          </div>
          <div className="row" style={{ flexWrap: 'wrap' }}>
            <button type="submit" className="btn btn-primary" disabled={busy || !resumes.length}>{busy ? <span className="spinner" /> : <Sparkles size={15} />}<span>{busy ? 'Analyzing...' : 'Save & Run AI Match'}</span></button>
            <button type="button" className="btn btn-secondary" disabled={busy || !form.title || !form.description} onClick={saveOnly}><Plus size={15} />Save Job Only</button>
          </div>
        </form>
      </div>

      {result && <MatchScore result={result} />}

      <div className="card stack-sm">
        <h3 className="card-title">Saved Jobs ({jobs.length})</h3>
        {!jobs.length ? <p className="form-hint">No saved job descriptions yet.</p> : jobs.map((job) => (
          <div key={job.id} className="item-box">
            <div className="row-between" style={{ flexWrap: 'wrap' }}>
              <div>
                <strong>{job.title}</strong>{job.company_name && <span className="form-hint"> • {job.company_name}</span>}
                <div className="form-hint">Min {job.min_years_experience}y • {job.required_skills.length} required skill(s)</div>
              </div>
              <div className="row">
                <button className="btn btn-primary btn-sm" disabled={busy || !resumes.length} onClick={() => matchSaved(job.id)}><Play size={13} />Match</button>
                <button className="btn btn-danger btn-sm" onClick={() => matchingService.deleteJob(job.id).then(load)}><Trash2 size={14} /></button>
              </div>
            </div>
            {job.required_skills.length > 0 && <div className="row-wrap" style={{ marginTop: 8 }}>{job.required_skills.map((s) => <span key={s} className="badge badge-neutral">{s}</span>)}</div>}
          </div>
        ))}
      </div>
    </div>
  );
}
