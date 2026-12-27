import { AlertCircle, Edit3, Plus, Trash2, X } from 'lucide-react';
import { useState } from 'react';
import { resumeService } from '../services/resumeService';
import { extractErrorMessage } from '../utils/validators';

const LEVELS = ['Beginner', 'Intermediate', 'Advanced', 'Expert'];

export default function SkillInput({ skills = [], onChanged }) {
  const [form, setForm] = useState({ name: '', proficiency: 'Intermediate', years_used: '' });
  const [editId, setEditId] = useState(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const reset = () => { setForm({ name: '', proficiency: 'Intermediate', years_used: '' }); setEditId(null); };

  const submit = async (e) => {
    e.preventDefault();
    if (!form.name.trim()) return;
    setBusy(true); setError('');
    try {
      const payload = { name: form.name.trim(), proficiency: form.proficiency, years_used: form.years_used ? Number(form.years_used) : null };
      editId ? await resumeService.updateSkill(editId, payload) : await resumeService.addSkill(payload);
      reset(); onChanged?.();
    } catch (err) {
      setError(extractErrorMessage(err, 'Failed to save skill.'));
    } finally { setBusy(false); }
  };

  const remove = async (id) => {
    try { await resumeService.deleteSkill(id); if (editId === id) reset(); onChanged?.(); }
    catch (err) { setError(extractErrorMessage(err, 'Failed to delete skill.')); }
  };

  return (
    <div className="stack-md">
      {error && <div className="alert alert-error"><AlertCircle size={16} /><span>{error}</span></div>}
      <form onSubmit={submit} className="grid-3" style={{ alignItems: 'end' }}>
        <div className="field">
          <label>{editId ? 'Edit Skill' : 'Skill Name'}</label>
          <input className="input" placeholder="e.g., Python, React, Docker" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required />
        </div>
        <div className="field">
          <label>Proficiency</label>
          <select className="select" value={form.proficiency} onChange={(e) => setForm({ ...form, proficiency: e.target.value })}>
            {LEVELS.map((l) => <option key={l}>{l}</option>)}
          </select>
        </div>
        <div className="row" style={{ alignItems: 'flex-end' }}>
          <div className="field" style={{ flex: 1 }}>
            <label>Years</label>
            <input className="input" type="number" min="0" max="50" step="0.01" placeholder="1.5" value={form.years_used} onChange={(e) => setForm({ ...form, years_used: e.target.value })} />
          </div>
          <button type="submit" className="btn btn-primary" disabled={busy}><Plus size={15} />{editId ? 'Update' : 'Add'}</button>
          {editId && <button type="button" className="btn btn-secondary" onClick={reset}><X size={15} /></button>}
        </div>
      </form>
      {skills.length === 0 ? <p className="form-hint">No skills added yet.</p> : (
        <div className="row-wrap">
          {skills.map((s) => (
            <span key={s.id} className="skill-chip">
              <strong>{s.name}</strong>
              <span className="form-hint">{s.proficiency}{s.years_used != null ? ` • ${s.years_used}y` : ''}</span>
              <button type="button" onClick={() => { setEditId(s.id); setForm({ name: s.name, proficiency: s.proficiency, years_used: s.years_used ?? '' }); }}><Edit3 size={13} /></button>
              <button type="button" onClick={() => remove(s.id)}><Trash2 size={13} /></button>
            </span>
          ))}
        </div>
      )}
    </div>
  );
}
