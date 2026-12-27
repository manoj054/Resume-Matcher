const EMAIL_RE = /^[a-z0-9.!#$%&'*+/=?^_`{|}~-]{1,64}@(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,24}$/;
const BLOCKED_DOMAINS = new Set([
  'mailinator.com', 'tempmail.com', 'temp-mail.org', '10minutemail.com',
  'guerrillamail.com', 'yopmail.com', 'trashmail.com', 'fakeinbox.com',
  'getnada.com', 'dispostable.com', 'example.com', 'test.com', 'fake.com',
]);

export function validateEmailAddress(email) {
  const val = (email || '').trim().toLowerCase();
  if (!val || val.includes('..') || !EMAIL_RE.test(val)) return 'Enter a valid email address (e.g., name@gmail.com).';
  const domain = val.split('@')[1];
  if (BLOCKED_DOMAINS.has(domain)) return `Domain "${domain}" is not allowed. Use a valid email.`;
  return '';
}

export function validatePassword(pwd) {
  if (!pwd || pwd.length < 8) return 'Password must be at least 8 characters long.';
  if (!/[A-Z]/.test(pwd) || !/[a-z]/.test(pwd) || !/[0-9]/.test(pwd)) return 'Password needs an uppercase letter, lowercase letter, and number.';
  return '';
}

export const formatFileSize = (b) => (!b ? '0 B' : b < 1024 ? `${b} B` : b < 1048576 ? `${(b / 1024).toFixed(1)} KB` : `${(b / 1048576).toFixed(2)} MB`);
export const formatDate = (iso) => (iso ? new Date(iso).toLocaleDateString(undefined, { year: 'numeric', month: 'short', day: 'numeric' }) : '—');
export const parseSkillsInput = (raw) => (raw || '').split(/[,\n]+/).map((s) => s.trim()).filter(Boolean);
export function extractErrorMessage(err, fallback = 'Something went wrong.') {
  const d = err?.response?.data?.detail;
  return typeof d === 'string' ? d : Array.isArray(d) ? d.map((x) => x.msg).join(' ') : err?.message || fallback;
}
