import { AlertCircle, Briefcase, Edit3, Plus, Trash2 } from 'lucide-react';
import { useState } from 'react';
import { resumeService } from '../services/resumeService';
import { extractErrorMessage } from '../utils/validators';

const EMPTY = { job_role: '', company_name: '', years_of_experience: '', start_date: '', end_date: '', is_current: false, description: '' };

export default function ExperienceForm({ experiences = [], onChanged }) {
  const [form, setForm] = useState(EMPTY);
  const [editId, setEditId] = useState(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.type === 'checkbox' ? e.target.checked : e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true); setError('');
    try {
      const payload = { ...form, years_of_experience: Number(form.years_of_experience || 0), start_date: form.start_date || null, end_date: form.is_current ? null : form.end_date || null };
      editId ? await resumeService.updateExperience(editId, payload) : await resumeService.addExperience(payload);
      setForm(EMPTY); setEditId(null); onChanged?.();
    } catch (err) {
      setError(extractErrorMessage(err, 'Failed to save experience.'));
    } finally { setBusy(false); }
  };

  const remove = async (id) => {
    try { await resumeService.deleteExperience(id); if (editId === id) { setEditId(null); setForm(EMPTY); } onChanged?.(); }
    catch (err) { setError(extractErrorMessage(err, 'Failed to delete experience.')); }
  };

  return (
    <div className="stack-lg">
      {error && <div className="alert alert-error"><AlertCircle size={16} /><span>{error}</span></div>}
      <form onSubmit={submit} className="stack-md">
        <div className="grid-3">
          <div className="field"><label>Job Role</label><input className="input" placeholder="Software Engineer" value={form.job_role} onChange={set('job_role')} required /></div>
          <div className="field"><label>Company Name</label><input className="input" placeholder="Acme Corp" value={form.company_name} onChange={set('company_name')} required /></div>
          <div className="field"><label>Years (decimals allowed)</label><input className="input" type="number" min="0" max="50" step="0.01" placeholder="e.g., 1.5 or 2.25" value={form.years_of_experience} onChange={set('years_of_experience')} required /></div>
        </div>
        <div className="grid-3" style={{ alignItems: 'center' }}>
          <div className="field"><label>Start Date</label><input className="input" type="month" value={form.start_date} onChange={set('start_date')} /></div>
          <div className="field"><label>End Date</label><input className="input" type="month" disabled={form.is_current} value={form.is_current ? '' : form.end_date} onChange={set('end_date')} /></div>
          <label className="row" style={{ marginTop: 18, fontSize: 13.5, cursor: 'pointer' }}><input type="checkbox" checked={form.is_current} onChange={set('is_current')} />Currently working here</label>
        </div>
        <div className="field"><label>Description</label><textarea className="textarea" style={{ minHeight: 75 }} placeholder="Key technologies and achievements..." value={form.description} onChange={set('description')} /></div>
        <div className="row">
          <button type="submit" className="btn btn-primary" disabled={busy}><Plus size={15} />{editId ? 'Update Experience' : 'Add Experience'}</button>
          {editId && <button type="button" className="btn btn-secondary" onClick={() => { setEditId(null); setForm(EMPTY); }}>Cancel</button>}
        </div>
      </form>

      <div className="stack-sm">
        {experiences.map((exp) => (
          <div key={exp.id} className="item-box">
            <div className="row-between">
              <div className="row"><Briefcase size={15} color="#4f46e5" /><strong>{exp.job_role}</strong><span className="form-hint">at {exp.company_name}</span></div>
              <div className="row">
                <span className="badge badge-primary">{exp.years_of_experience}y</span>
                {exp.is_current && <span className="badge badge-accepted">Current</span>}
                <button className="btn btn-secondary btn-sm" type="button" onClick={() => { setEditId(exp.id); setForm({ ...exp, years_of_experience: String(exp.years_of_experience), start_date: exp.start_date || '', end_date: exp.end_date || '' }); }}><Edit3 size={13} /></button>
                <button className="btn btn-danger btn-sm" type="button" onClick={() => remove(exp.id)}><Trash2 size={13} /></button>
              </div>
            </div>
            {exp.description && <p className="form-hint" style={{ marginTop: 6 }}>{exp.description}</p>}
          </div>
        ))}
      </div>
    </div>
  );
}
