import { useEffect } from 'react';
import { useAuthStore } from '../store/authStore';

export const useAuth = () => {
  const { token, user, isAuthenticated, login, logout, initialize } = useAuthStore();

  useEffect(() => {
    initialize();
  }, [initialize]);

  return {
    token,
    user,
    isAuthenticated,
    login,
    logout,
  };
};
