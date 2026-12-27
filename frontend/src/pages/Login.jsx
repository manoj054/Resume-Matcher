import { AlertCircle, CheckCircle2, Eye, EyeOff, KeyRound, Lock, Mail, Sparkles } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { authService } from '../services/authService';
import { extractErrorMessage, validateEmailAddress, validatePassword } from '../utils/validators';

export function useGoogleButton(ref, text, onError, onBusy) {
  const { googleSignIn, authConfig } = useAuth();
  const navigate = useNavigate();
  const clientId = import.meta.env.VITE_GOOGLE_CLIENT_ID || authConfig?.google_client_id || '';

  useEffect(() => {
    if (!clientId || !ref.current || !window.google?.accounts?.id) return;
    try {
      window.google.accounts.id.initialize({
        client_id: clientId,
        callback: async ({ credential }) => {
          if (!credential) return;
          onError(''); onBusy(true);
          try { await googleSignIn(credential); navigate('/dashboard'); }
          catch (err) { onError(extractErrorMessage(err, 'Google authentication failed.')); }
          finally { onBusy(false); }
        },
      });
      ref.current.innerHTML = '';
      window.google.accounts.id.renderButton(ref.current, { theme: 'outline', size: 'large', width: '100%', text });
    } catch { /* ignore offline GIS errors */ }
  }, [clientId, ref, text, googleSignIn, navigate, onError, onBusy]);

  return Boolean(clientId);
}

export function PasswordField({ id, label, value, onChange, placeholder }) {
  const [visible, setVisible] = useState(false);
  const [locked, setLocked] = useState(true);
  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      <div className="input-icon-wrap">
        <Lock size={16} className="input-icon-left" />
        <input
          id={id}
          name={`pwd_${id}`}
          className="input has-left has-right"
          type={visible ? 'text' : 'password'}
          placeholder={placeholder}
          value={value}
          onChange={onChange}
          autoComplete="new-password"
          readOnly={locked}
          onFocus={() => setLocked(false)}
          onPointerDown={() => setLocked(false)}
          required
        />
        <button
          type="button"
          className="input-icon-right"
          onClick={() => setVisible((v) => !v)}
          aria-label={visible ? 'Hide password' : 'Show password'}
        >
          {visible ? <EyeOff size={16} /> : <Eye size={16} />}
        </button>
      </div>
    </div>
  );
}

export default function Login() {
  const { login, verifyEmail, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const googleRef = useRef(null);

  const [mode, setMode] = useState('login');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [emailLocked, setEmailLocked] = useState(true);
  const [token, setToken] = useState(params.get('verify_token') || '');
  const [showVerify, setShowVerify] = useState(Boolean(params.get('verify_token')));

  const [resetEmail, setResetEmail] = useState('');
  const [otp, setOtp] = useState('');
  const [resetSessionToken, setResetSessionToken] = useState('');
  const [devOtpHint, setDevOtpHint] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmNewPassword, setConfirmNewPassword] = useState('');

  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [info, setInfo] = useState('');
  const googleEnabled = useGoogleButton(googleRef, 'continue_with', setError, setBusy);

  useEffect(() => { if (isAuthenticated) navigate('/dashboard', { replace: true }); }, [isAuthenticated, navigate]);
  useEffect(() => {
    const t = params.get('verify_token');
    if (!t) return;
    verifyEmail(t).then((r) => { setInfo(r.message); setShowVerify(false); }).catch((e) => setError(extractErrorMessage(e)));
  }, [params, verifyEmail]);

  const submit = async (e) => {
    e.preventDefault(); setError(''); setInfo('');
    const err = validateEmailAddress(email);
    if (err) return setError(err);
    setBusy(true);
    try { await login(email, password); navigate('/dashboard'); }
    catch (ex) {
      const m = extractErrorMessage(ex, 'Sign in failed.');
      setError(m);
      if (m.toLowerCase().includes('not verified')) setShowVerify(true);
    } finally { setBusy(false); }
  };

  const confirmVerify = async (e) => {
    e.preventDefault(); setError(''); setInfo('');
    try { const r = await verifyEmail(token.trim()); setInfo(r.message); setToken(''); setShowVerify(false); }
    catch (ex) { setError(extractErrorMessage(ex, 'Invalid verification token.')); }
  };

  const requestReset = async (e) => {
    e?.preventDefault(); setError(''); setInfo(''); setDevOtpHint('');
    const err = validateEmailAddress(resetEmail);
    if (err) return setError(err);
    setBusy(true);
    try {
      const data = await authService.forgotPassword(resetEmail.trim().toLowerCase());
      setInfo(data.message);
      setOtp('');
      setResetSessionToken('');
      if (data.dev_otp) setDevOtpHint(data.dev_otp);
      setMode('verify_otp');
    } catch (ex) {
      setError(extractErrorMessage(ex, 'Could not send OTP.'));
    } finally { setBusy(false); }
  };

  const confirmResetOtp = async (e) => {
    e.preventDefault(); setError(''); setInfo('');
    if (!/^\d{6}$/.test(otp.trim())) return setError('Enter the 6-digit OTP sent to your email.');
    setBusy(true);
    try {
      const data = await authService.verifyResetOtp(resetEmail.trim().toLowerCase(), otp.trim());
      setResetSessionToken(data.reset_session_token);
      setDevOtpHint('');
      setInfo(data.message);
      setMode('reset');
    } catch (ex) {
      setError(extractErrorMessage(ex, 'Invalid or expired OTP.'));
    } finally { setBusy(false); }
  };

  const submitNewPassword = async (e) => {
    e.preventDefault(); setError(''); setInfo('');
    if (!resetSessionToken) return setError('Please verify your OTP first.');
    const pwdErr = validatePassword(newPassword);
    if (pwdErr) return setError(pwdErr);
    if (newPassword !== confirmNewPassword) return setError('New passwords do not match.');
    setBusy(true);
    try {
      const data = await authService.resetPassword(resetEmail.trim().toLowerCase(), resetSessionToken, newPassword);
      setInfo(data.message);
      setPassword(''); setOtp(''); setResetSessionToken(''); setDevOtpHint(''); setNewPassword(''); setConfirmNewPassword('');
      setMode('login');
    } catch (ex) {
      setError(extractErrorMessage(ex, 'Password reset failed.'));
    } finally { setBusy(false); }
  };

  const switchMode = (next) => { setError(''); setInfo(''); setDevOtpHint(''); setMode(next); };

  return (
    <div className="auth-page-centered">
      <div className="auth-card auth-card-elevated">
        <div className="auth-logo-row">
          <div className="brand-icon"><Sparkles size={20} /></div>
          <span style={{ fontWeight: 800, fontSize: 17 }}>AI Resume Matcher</span>
        </div>

        <h2 style={{ fontSize: 24, fontWeight: 800, marginBottom: 4 }}>
          {mode === 'login' ? 'Sign in' : mode === 'forgot' ? 'Forgot password' : mode === 'verify_otp' ? 'Verify OTP' : 'Set new password'}
        </h2>
        <p className="card-subtitle" style={{ marginBottom: 20 }}>
          {mode === 'login'
            ? 'Use your email and password or continue with Google.'
            : mode === 'forgot'
            ? 'Step 1 of 3: Enter your registered email to receive a 6-digit OTP.'
            : mode === 'verify_otp'
            ? `Step 2 of 3: Enter the 6-digit OTP sent to ${resetEmail}.`
            : 'Step 3 of 3: OTP confirmed. Enter your new password below.'}
        </p>

        {error && <div className="alert alert-error" style={{ marginBottom: 14 }}><AlertCircle size={16} /><span>{error}</span></div>}
        {info && <div className="alert alert-success" style={{ marginBottom: 14 }}><CheckCircle2 size={16} /><span>{info}</span></div>}

        {mode === 'forgot' && (
          <form onSubmit={requestReset} className="stack-md" autoComplete="off">
            <div className="field">
              <label htmlFor="reset-email">Email</label>
              <div className="input-icon-wrap">
                <Mail size={16} className="input-icon-left" />
                <input
                  id="reset-email"
                  className="input has-left"
                  type="email"
                  placeholder="Enter your registered email"
                  value={resetEmail}
                  onChange={(e) => setResetEmail(e.target.value)}
                  autoComplete="off"
                  required
                />
              </div>
            </div>
            <button type="submit" className="btn btn-primary btn-block" disabled={busy}>
              {busy ? <span className="spinner" /> : 'Send OTP'}
            </button>
            <button type="button" className="btn btn-secondary btn-block" onClick={() => switchMode('login')}>
              Back to Sign In
            </button>
          </form>
        )}

        {mode === 'verify_otp' && (
          <form onSubmit={confirmResetOtp} className="stack-md" autoComplete="off">
            {devOtpHint && (
              <div className="alert alert-warning">
                <div>
                  <strong>SMTP Not Configured Yet</strong>
                  <div className="form-hint" style={{ marginTop: 2 }}>
                    Set <code>SMTP_HOST</code>, <code>SMTP_USERNAME</code>, and <code>SMTP_PASSWORD</code> in <code>backend/.env</code> to send real emails to Gmail.
                    <br />
                    Dev OTP: <strong style={{ letterSpacing: '0.18em' }}>{devOtpHint}</strong>
                  </div>
                </div>
              </div>
            )}

            <div className="field">
              <label htmlFor="reset-otp">Email OTP</label>
              <div className="input-icon-wrap">
                <KeyRound size={16} className="input-icon-left" />
                <input
                  id="reset-otp"
                  className="input has-left"
                  inputMode="numeric"
                  maxLength={6}
                  placeholder="Enter 6-digit OTP"
                  value={otp}
                  onChange={(e) => setOtp(e.target.value.replace(/\D/g, '').slice(0, 6))}
                  style={{ letterSpacing: '0.2em', fontWeight: 600 }}
                  autoComplete="one-time-code"
                  required
                />
              </div>
            </div>

            <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: -8 }}>
              <button
                type="button"
                disabled={busy}
                style={{ background: 'none', border: 'none', color: 'var(--muted)', fontSize: 13, cursor: 'pointer' }}
                onClick={() => switchMode('forgot')}
              >
                Change email
              </button>
              <button
                type="button"
                disabled={busy}
                style={{ background: 'none', border: 'none', color: 'var(--primary)', fontSize: 13, cursor: 'pointer', fontWeight: 500 }}
                onClick={requestReset}
              >
                Resend OTP
              </button>
            </div>

            <button type="submit" className="btn btn-primary btn-block" disabled={busy || otp.length !== 6}>
              {busy ? <span className="spinner" /> : 'Verify OTP'}
            </button>
            <button type="button" className="btn btn-secondary btn-block" onClick={() => switchMode('login')}>
              Back to Sign In
            </button>
          </form>
        )}

        {mode === 'reset' && (
          <form onSubmit={submitNewPassword} className="stack-md" autoComplete="off">

            <PasswordField
              id="new-password"
              label="New Password"
              placeholder="Min 8 chars, upper, lower & number"
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
            />

            <PasswordField
              id="confirm-new-password"
              label="Confirm New Password"
              placeholder="Re-enter new password"
              value={confirmNewPassword}
              onChange={(e) => setConfirmNewPassword(e.target.value)}
            />

            <button type="submit" className="btn btn-primary btn-block" disabled={busy}>
              {busy ? <span className="spinner" /> : 'Change Password'}
            </button>
            <button type="button" className="btn btn-secondary btn-block" onClick={() => switchMode('login')}>
              Back to Sign In
            </button>
          </form>
        )}

        {mode === 'login' && (
          <>
            <form onSubmit={submit} className="stack-md" autoComplete="off">
              <div className="field">
                <label htmlFor="login-email">Email</label>
                <div className="input-icon-wrap">
                  <Mail size={16} className="input-icon-left" />
                  <input
                    id="login-email"
                    name="login_email_field"
                    className="input has-left"
                    type="email"
                    placeholder="Enter your email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    autoComplete="off"
                    readOnly={emailLocked}
                    onFocus={() => setEmailLocked(false)}
                    onPointerDown={() => setEmailLocked(false)}
                    required
                  />
                </div>
              </div>

              <PasswordField
                id="login-password"
                label="Password"
                placeholder="Enter your password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />

              <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: -8 }}>
                <button
                  type="button"
                  style={{ background: 'none', border: 'none', color: 'var(--primary)', fontSize: 13, cursor: 'pointer', fontWeight: 500 }}
                  onClick={() => { setResetEmail(email); switchMode('forgot'); }}
                >
                  Forgot password?
                </button>
              </div>

              <button type="submit" className="btn btn-primary btn-block" disabled={busy}>
                {busy ? <span className="spinner" /> : 'Sign In'}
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
                Continue with Google
              </button>
            )}

            <div style={{ textAlign: 'center', marginTop: 14 }}>
              <button
                type="button"
                style={{ background: 'none', border: 'none', color: 'var(--primary)', fontSize: 13, cursor: 'pointer' }}
                onClick={() => setShowVerify((v) => !v)}
              >
                {showVerify ? 'Hide verification' : 'Verify email token'}
              </button>
            </div>

            {showVerify && (
              <form onSubmit={confirmVerify} className="stack-sm" style={{ marginTop: 12, paddingTop: 12, borderTop: '1px solid var(--border)' }}>
                <input className="input" placeholder="Paste verification token" value={token} onChange={(e) => setToken(e.target.value)} />
                <button type="submit" className="btn btn-secondary btn-sm">Confirm Verification</button>
              </form>
            )}

            <p className="form-hint" style={{ textAlign: 'center', marginTop: 18 }}>
              No account? <Link to="/register" style={{ fontWeight: 600 }}>Create one</Link>
            </p>
          </>
        )}
      </div>
    </div>
  );
}
