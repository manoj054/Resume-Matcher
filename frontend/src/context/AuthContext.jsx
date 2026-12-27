import { createContext, useCallback, useEffect, useState } from 'react';
import { authService } from '../services/authService';

export const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try { return JSON.parse(localStorage.getItem('arm_user') || 'null'); } catch { return null; }
  });
  const [token, setToken] = useState(() => localStorage.getItem('arm_access_token'));
  const [loading, setLoading] = useState(Boolean(token));
  const [authConfig, setAuthConfig] = useState({ google_enabled: false, google_client_id: null });

  const persist = useCallback((accessToken, userData) => {
    localStorage.setItem('arm_access_token', accessToken);
    localStorage.setItem('arm_user', JSON.stringify(userData));
    setToken(accessToken);
    setUser(userData);
  }, []);

  const logout = useCallback(() => {
    localStorage.removeItem('arm_access_token');
    localStorage.removeItem('arm_user');
    setToken(null);
    setUser(null);
  }, []);

  const refreshProfile = useCallback(async () => {
    const profile = await authService.getProfile();
    setUser(profile);
    localStorage.setItem('arm_user', JSON.stringify(profile));
    return profile;
  }, []);

  useEffect(() => { authService.getConfig().then(setAuthConfig).catch(() => {}); }, []);
  useEffect(() => {
    window.addEventListener('arm:unauthorized', logout);
    return () => window.removeEventListener('arm:unauthorized', logout);
  }, [logout]);
  useEffect(() => {
    if (!token) { setLoading(false); return; }
    refreshProfile().catch(logout).finally(() => setLoading(false));
  }, [token, logout, refreshProfile]);

  const login = useCallback(async (email, password) => {
    const data = await authService.login({ email, password });
    persist(data.access_token, data.user);
    return data;
  }, [persist]);

  const googleSignIn = useCallback(async (idToken) => {
    const data = await authService.googleSignIn(idToken);
    persist(data.access_token, data.user);
    return data;
  }, [persist]);

  return (
    <AuthContext.Provider value={{
      user, token, loading, isAuthenticated: Boolean(token && user), authConfig,
      login, googleSignIn, register: authService.register, verifyEmail: authService.verifyEmail,
      logout, refreshProfile,
    }}>
      {children}
    </AuthContext.Provider>
  );
}
