import api from './api';

export const authService = {
  getConfig: () => api.get('/api/auth/config').then((r) => r.data),
  register: (payload) => api.post('/api/auth/register', payload).then((r) => r.data),
  verifyEmail: (token) => api.post('/api/auth/verify-email', { token }).then((r) => r.data),
  forgotPassword: (email) => api.post('/api/auth/forgot-password', { email }).then((r) => r.data),
  verifyResetOtp: (email, otp) => api.post('/api/auth/verify-reset-otp', { email, otp }).then((r) => r.data),
  resetPassword: (email, reset_session_token, new_password) => api.post('/api/auth/reset-password', { email, reset_session_token, new_password }).then((r) => r.data),
  login: (payload) => api.post('/api/auth/login', payload).then((r) => r.data),
  googleSignIn: (id_token) => api.post('/api/auth/google', { id_token }).then((r) => r.data),
  getProfile: () => api.get('/api/users/me').then((r) => r.data),
  updateProfile: (payload) => api.put('/api/users/me', payload).then((r) => r.data),
};
