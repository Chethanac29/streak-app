import { useEffect } from 'react'
import useAuthStore from '../store/authStore'
import { authAPI } from '../services/api'

export const useAuth = () => {
  const { user, token, isAuthenticated } = useAuthStore()

  useEffect(() => {
    // Verify token on mount
    if (token && !user) {
      authAPI.getCurrentUser()
        .then((res) => useAuthStore.setState({ user: res.data }))
        .catch(() => useAuthStore.setState({ token: null }))
    }
  }, [token, user])

  return {
    user,
    token,
    isAuthenticated: isAuthenticated(),
  }
}
