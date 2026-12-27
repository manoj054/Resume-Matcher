import { AlertCircle, CheckCircle2, Mail, Sparkles, User } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { PasswordField, useGoogleButton } from './Login';
import { extractErrorMessage, validateEmailAddress, validatePassword } from '../utils/validators';

export default function Register() {
  const { register, verifyEmail, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const googleRef = useRef(null);

  const [form, setForm] = useState({ full_name: '', email: '', password: '', confirm: '' });
  const [emailLocked, setEmailLocked] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [created, setCreated] = useState(null);
  const googleEnabled = useGoogleButton(googleRef, 'signup_with', setError, setBusy);

  useEffect(() => { if (isAuthenticated) navigate('/dashboard', { replace: true }); }, [isAuthenticated, navigate]);
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault(); setError('');
    if (form.full_name.trim().length < 2) return setError('Enter your full name.');
    const err = validateEmailAddress(form.email) || validatePassword(form.password);
    if (err) return setError(err);
    if (form.password !== form.confirm) return setError('Passwords do not match.');
    setBusy(true);
    try { setCreated(await register({ full_name: form.full_name.trim(), email: form.email.trim().toLowerCase(), password: form.password })); }
    catch (ex) { setError(extractErrorMessage(ex, 'Registration failed.')); }
    finally { setBusy(false); }
  };

  const instantVerify = async () => {
    setBusy(true);
    try { await verifyEmail(created.dev_verification_token); navigate('/login', { replace: true }); }
    catch (ex) { setError(extractErrorMessage(ex)); }
    finally { setBusy(false); }
  };

  return (
    <div className="auth-page-centered">
      <div className="auth-card auth-card-elevated">
        <div className="auth-logo-row">
          <div className="brand-icon"><Sparkles size={20} /></div>
          <span style={{ fontWeight: 800, fontSize: 17 }}>AI Resume Matcher</span>
        </div>

        <h2 style={{ fontSize: 24, fontWeight: 800, marginBottom: 4 }}>Create account</h2>
        <p className="card-subtitle" style={{ marginBottom: 20 }}>Register with your email and password or Google account.</p>

        {error && <div className="alert alert-error" style={{ marginBottom: 14 }}><AlertCircle size={16} /><span>{error}</span></div>}

        {created ? (
          <div className="stack-md">
            <div className="alert alert-success"><CheckCircle2 size={17} /><span><strong>{created.email}</strong> — {created.message}</span></div>
            {created.dev_verification_token && (
              <div className="alert alert-warning">
                <div>
                  <strong>Verify Email</strong>
                  <p className="form-hint" style={{ marginTop: 3 }}>SMTP is not configured locally. Click below to verify:</p>
                  <button type="button" className="btn btn-primary btn-sm" style={{ marginTop: 8 }} onClick={instantVerify} disabled={busy}>
                    Verify Email & Continue
                  </button>
                </div>
              </div>
            )}
            <Link to="/login" className="btn btn-secondary btn-block">Go to Sign In</Link>
          </div>
        ) : (
          <>
            <form onSubmit={submit} className="stack-md" autoComplete="off">
              <div className="field">
                <label htmlFor="reg-name">Full Name</label>
                <div className="input-icon-wrap">
                  <User size={16} className="input-icon-left" />
                  <input id="reg-name" name="reg_full_name" className="input has-left" placeholder="Enter your full name" value={form.full_name} onChange={set('full_name')} autoComplete="off" required />
                </div>
              </div>

              <div className="field">
                <label htmlFor="reg-email">Email</label>
                <div className="input-icon-wrap">
                  <Mail size={16} className="input-icon-left" />
                  <input
                    id="reg-email"
                    name="reg_email_field"
                    className="input has-left"
                    type="email"
                    placeholder="Enter your email"
                    value={form.email}
                    onChange={set('email')}
                    autoComplete="off"
                    readOnly={emailLocked}
                    onFocus={() => setEmailLocked(false)}
                    onPointerDown={() => setEmailLocked(false)}
                    required
                  />
                </div>
              </div>

              <PasswordField
                id="reg-password"
                label="Password"
                placeholder="Min 8 chars, upper, lower & number"
                value={form.password}
                onChange={set('password')}
              />

              <PasswordField
                id="reg-confirm"
                label="Confirm Password"
                placeholder="Re-enter your password"
                value={form.confirm}
                onChange={set('confirm')}
              />

              <button type="submit" className="btn btn-primary btn-block" disabled={busy}>
                {busy ? <span className="spinner" /> : 'Create Account'}
              </button>
            </form>

            <div className="divider">OR</div>
            {googleEnabled ? (
              <div ref={googleRef} style={{ minHeight: 42, display: 'flex', justifyContent: 'center' }} />
            ) : (
              <button
                type="button"
                className="btn btn-secondary btn-block"
                onClick={() => setError('Set GOOGLE_CLIENT_ID in backend/.env and VITE_GOOGLE_CLIENT_ID in frontend/.env.')}
              >
                Sign up with Google
              </button>
            )}
          </>
        )}

        <p className="form-hint" style={{ textAlign: 'center', marginTop: 18 }}>
          Already have an account? <Link to="/login" style={{ fontWeight: 600 }}>Sign in</Link>
        </p>
      </div>
    </div>
  );
}
