import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import {
  fetchMe,
  googleLogin as googleLoginRequest,
  login as loginRequest,
  register as registerRequest,
  type User,
} from '../api/auth'

interface AuthContextValue {
  user: User | null
  isLoading: boolean
  login: (email: string, password: string) => Promise<void>
  register: (email: string, password: string) => Promise<void>
  googleLogin: (idToken: string) => Promise<void>
  refreshUser: () => Promise<void>
  logout: () => void
}

const AuthContext = createContext<AuthContextValue | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    const token = localStorage.getItem('access_token')
    if (!token) {
      setIsLoading(false)
      return
    }
    fetchMe()
      .then(setUser)
      .catch(() => {
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
      })
      .finally(() => setIsLoading(false))
  }, [])

  async function login(email: string, password: string) {
    const tokens = await loginRequest(email, password)
    localStorage.setItem('access_token', tokens.access)
    localStorage.setItem('refresh_token', tokens.refresh)
    setUser(await fetchMe())
  }

  async function register(email: string, password: string) {
    const result = await registerRequest(email, password)
    localStorage.setItem('access_token', result.access)
    localStorage.setItem('refresh_token', result.refresh)
    setUser(result.user)
  }

  async function googleLogin(idToken: string) {
    const result = await googleLoginRequest(idToken)
    localStorage.setItem('access_token', result.access)
    localStorage.setItem('refresh_token', result.refresh)
    setUser(result.user)
  }

  async function refreshUser() {
    setUser(await fetchMe())
  }

  function logout() {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    setUser(null)
  }

  return (
    <AuthContext.Provider
      value={{ user, isLoading, login, register, googleLogin, refreshUser, logout }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}
