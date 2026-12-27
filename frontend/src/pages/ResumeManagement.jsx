import { FileText, Star, Trash2 } from 'lucide-react';
import { useCallback, useEffect, useState } from 'react';
import ExperienceForm from '../components/ExperienceForm';
import ResumeUpload from '../components/ResumeUpload';
import SkillInput from '../components/SkillInput';
import { resumeService } from '../services/resumeService';
import { formatDate, formatFileSize } from '../utils/validators';

export default function ResumeManagement() {
  const [data, setData] = useState({ resumes: [], skills: [], experiences: [] });
  const load = useCallback(async () => {
    const [resumes, skills, experiences] = await Promise.all([
      resumeService.listResumes(),
      resumeService.listSkills(),
      resumeService.listExperiences(),
    ]);
    setData({ resumes, skills, experiences });
  }, []);

  useEffect(() => { load(); }, [load]);

  return (
    <div className="stack-lg">
      <div className="card">
        <div className="card-header"><div><h3 className="card-title">Upload Resume (PDF / DOCX)</h3><p className="card-subtitle">Text, skills, and experience are extracted automatically.</p></div></div>
        <ResumeUpload onUploaded={load} />
      </div>

      <div className="card stack-sm">
        <h3 className="card-title">Uploaded Resumes ({data.resumes.length})</h3>
        {data.resumes.length === 0 ? <p className="form-hint">No resumes uploaded yet.</p> : data.resumes.map((r) => (
          <div key={r.id} className={`item-box ${r.is_primary ? 'primary' : ''}`}>
            <div className="row-between" style={{ flexWrap: 'wrap' }}>
              <div>
                <div className="row">
                  <FileText size={15} color="#4f46e5" /><strong>{r.title}</strong>
                  <span className="badge badge-neutral">{r.file_type.toUpperCase()}</span>
                  {r.is_primary && <span className="badge badge-primary"><Star size={11} />Primary</span>}
                </div>
                <div className="form-hint">{r.original_filename} • {formatFileSize(r.file_size_bytes)} • {formatDate(r.uploaded_at)}{r.extracted_years_experience ? ` • ~${r.extracted_years_experience}y exp` : ''}</div>
              </div>
              <div className="row">
                {!r.is_primary && <button className="btn btn-secondary btn-sm" onClick={() => resumeService.updateResume(r.id, { is_primary: true }).then(load)}>Set Primary</button>}
                <button className="btn btn-danger btn-sm" onClick={() => resumeService.deleteResume(r.id).then(load)}><Trash2 size={14} /></button>
              </div>
            </div>
            {r.extracted_skills?.length > 0 && (
              <div className="row-wrap" style={{ marginTop: 8 }}>{r.extracted_skills.map((s) => <span key={s} className="badge badge-neutral">{s}</span>)}</div>
            )}
          </div>
        ))}
      </div>

      <div className="card stack-sm">
        <h3 className="card-title">Skills ({data.skills.length})</h3>
        <SkillInput skills={data.skills} onChanged={load} />
      </div>

      <div className="card stack-sm">
        <h3 className="card-title">Professional Experience ({data.experiences.length})</h3>
        <ExperienceForm experiences={data.experiences} onChanged={load} />
      </div>
    </div>
  );
}
