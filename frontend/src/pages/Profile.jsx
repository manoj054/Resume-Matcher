import { AlertCircle, CheckCircle2, ShieldCheck, Save } from 'lucide-react';
import { useState } from 'react';
import { useAuth } from '../hooks/useAuth';
import { authService } from '../services/authService';
import { extractErrorMessage, formatDate } from '../utils/validators';

export default function Profile() {
  const { user, refreshProfile } = useAuth();
  const [fullName, setFullName] = useState(user?.full_name || '');
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    setError('');
    setSuccess('');
    try {
      await authService.updateProfile({ full_name: fullName.trim() });
      await refreshProfile();
      setSuccess('Profile updated successfully.');
    } catch (err) {
      setError(extractErrorMessage(err, 'Failed to update profile.'));
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="stack-lg" style={{ maxWidth: 720 }}>
      <div className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title">Verified Account Details</h3>
            <p className="card-subtitle">Manage your identity and authentication information.</p>
          </div>
          <span className="badge badge-accepted">
            <ShieldCheck size={13} /> Verified Email
          </span>
        </div>

        {error && (
          <div className="alert alert-error" style={{ marginBottom: 14 }}>
            <AlertCircle size={17} />
            <span>{error}</span>
          </div>
        )}
        {success && (
          <div className="alert alert-success" style={{ marginBottom: 14 }}>
            <CheckCircle2 size={17} />
            <span>{success}</span>
          </div>
        )}

        <form onSubmit={handleSave} className="stack-md">
          <div className="field">
            <label htmlFor="profile-name">Full Name</label>
            <input
              id="profile-name"
              className="input"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              required
            />
          </div>
          <div className="field">
            <label>Email</label>
            <input className="input" value={user?.email || ''} disabled />
          </div>
          <div className="grid-2">
            <div className="field">
              <label>Authentication Provider</label>
              <input
                className="input"
                value={(user?.auth_provider || 'local').toUpperCase()}
                disabled
              />
            </div>
            <div className="field">
              <label>Member Since</label>
              <input className="input" value={formatDate(user?.created_at)} disabled />
            </div>
          </div>

          <button type="submit" className="btn btn-primary" disabled={saving}>
            <Save size={16} />
            <span>{saving ? 'Saving...' : 'Save Changes'}</span>
          </button>
        </form>
      </div>
    </div>
  );
}
