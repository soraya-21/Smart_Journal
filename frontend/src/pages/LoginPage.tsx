import { GoogleLogin } from '@react-oauth/google'
import { useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'
import { SunBlob } from '../components/illustrations/SunBlob'
import { googleSignInAvailable } from '../utils/platform'

export function LoginPage() {
  const { login, googleLogin } = useAuth()
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [isSubmitting, setIsSubmitting] = useState(false)

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setError(null)
    setIsSubmitting(true)
    try {
      await login(email, password)
      navigate('/')
    } catch {
      setError('Invalid email or password.')
    } finally {
      setIsSubmitting(false)
    }
  }

  async function handleGoogleSuccess(credential?: string) {
    if (!credential) return
    setError(null)
    try {
      await googleLogin(credential)
      navigate('/')
    } catch {
      setError('Could not sign in with Google.')
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-page__illustration">
        <SunBlob />
      </div>
      <div className="auth-page__form">
        <h1>Log in</h1>
        <form onSubmit={handleSubmit}>
          <label>
            Email
            <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
          </label>
          <label>
            Password
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </label>
          {error && <p className="form-error">{error}</p>}
          <button type="submit" disabled={isSubmitting}>
            {isSubmitting ? 'Logging in…' : 'Log in'}
          </button>
        </form>

        {googleSignInAvailable && (
          <>
            <div className="auth-divider">or</div>
            <div className="google-login-wrapper">
              <GoogleLogin
                onSuccess={(response) => handleGoogleSuccess(response.credential)}
                onError={() => setError('Could not sign in with Google.')}
              />
            </div>
          </>
        )}

        <p>
          No account yet? <Link to="/register">Register</Link>
        </p>
      </div>
    </div>
  )
}
