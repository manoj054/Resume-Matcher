import { AlertCircle, CheckCircle2, FileUp, UploadCloud } from 'lucide-react';
import { useRef, useState } from 'react';
import { resumeService } from '../services/resumeService';
import { extractErrorMessage, formatFileSize } from '../utils/validators';

export default function ResumeUpload({ onUploaded }) {
  const inputRef = useRef(null);
  const [file, setFile] = useState(null);
  const [title, setTitle] = useState('');
  const [autoSkills, setAutoSkills] = useState(true);
  const [dragging, setDragging] = useState(false);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState({ type: '', text: '' });

  const pick = (f) => {
    setMsg({ type: '', text: '' });
    if (!f) return;
    if (!/\.(pdf|docx)$/i.test(f.name)) return setMsg({ type: 'error', text: 'Only PDF and DOCX files are allowed.' });
    if (f.size > 10 * 1024 * 1024) return setMsg({ type: 'error', text: 'File size must be 10 MB or smaller.' });
    setFile(f);
    if (!title) setTitle(f.name.replace(/\.(pdf|docx)$/i, '').replace(/[_-]+/g, ' '));
  };

  const submit = async (e) => {
    e.preventDefault();
    if (!file) return setMsg({ type: 'error', text: 'Select a PDF or DOCX resume.' });
    setBusy(true);
    setMsg({ type: '', text: '' });
    try {
      const data = await resumeService.uploadResume(file, title, autoSkills);
      setMsg({ type: 'success', text: `Uploaded "${data.title}" — ${data.extracted_skills.length} skill(s) detected.` });
      setFile(null); setTitle('');
      if (inputRef.current) inputRef.current.value = '';
      onUploaded?.(data);
    } catch (err) {
      setMsg({ type: 'error', text: extractErrorMessage(err, 'Upload failed.') });
    } finally {
      setBusy(false);
    }
  };

  return (
    <form className="stack-md" onSubmit={submit}>
      {msg.text && (
        <div className={`alert alert-${msg.type}`}>
          {msg.type === 'error' ? <AlertCircle size={16} /> : <CheckCircle2 size={16} />}
          <span>{msg.text}</span>
        </div>
      )}
      <div
        className={`dropzone ${dragging ? 'dragging' : ''}`}
        onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => { e.preventDefault(); setDragging(false); pick(e.dataTransfer.files?.[0]); }}
        onClick={() => inputRef.current?.click()}
      >
        <input ref={inputRef} type="file" accept=".pdf,.docx" hidden onChange={(e) => pick(e.target.files?.[0])} />
        <UploadCloud size={32} color="#4f46e5" />
        <div style={{ marginTop: 8, fontWeight: 600 }}>{file ? file.name : 'Click or drag & drop PDF / DOCX resume'}</div>
        <div className="form-hint">{file ? `${formatFileSize(file.size)} • Ready to upload` : 'Max size: 10 MB'}</div>
      </div>
      <div className="grid-2">
        <div className="field">
          <label htmlFor="resume-title">Resume Title</label>
          <input id="resume-title" className="input" placeholder="e.g., Backend Engineer Resume" value={title} onChange={(e) => setTitle(e.target.value)} />
        </div>
        <label className="row" style={{ fontSize: 13.5, cursor: 'pointer', alignSelf: 'end', marginBottom: 10 }}>
          <input type="checkbox" checked={autoSkills} onChange={(e) => setAutoSkills(e.target.checked)} />
          Auto-add extracted skills to my profile
        </label>
      </div>
      <button type="submit" className="btn btn-primary" disabled={busy || !file}>
        {busy ? <span className="spinner" /> : <FileUp size={16} />}
        <span>{busy ? 'Parsing...' : 'Upload & Analyze Resume'}</span>
      </button>
    </form>
  );
}
