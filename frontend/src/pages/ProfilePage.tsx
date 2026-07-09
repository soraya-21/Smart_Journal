import { useState, type FormEvent } from 'react'
import { changePassword, updateProfile } from '../api/auth'
import { useAuth } from '../auth/AuthContext'
import { ThemePicker } from '../components/ThemePicker'
import { usePushSubscription } from '../hooks/usePushSubscription'

const TIMEZONES: string[] =
  typeof Intl.supportedValuesOf === 'function' ? Intl.supportedValuesOf('timeZone') : ['UTC']

function AccountSection() {
  const { user, refreshUser } = useAuth()
  const [timezone, setTimezone] = useState(user?.timezone ?? 'UTC')
  const [isSaving, setIsSaving] = useState(false)
  const [success, setSuccess] = useState(false)

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setIsSaving(true)
    setSuccess(false)
    try {
      await updateProfile(timezone)
      await refreshUser()
      setSuccess(true)
    } finally {
      setIsSaving(false)
    }
  }

  return (
    <section>
      <h2>Account</h2>
      <form onSubmit={handleSubmit}>
        <label>
          Email
          <input type="email" value={user?.email ?? ''} disabled />
        </label>
        <label>
          Timezone
          <select value={timezone} onChange={(e) => setTimezone(e.target.value)}>
            {TIMEZONES.map((tz) => (
              <option key={tz} value={tz}>
                {tz}
              </option>
            ))}
          </select>
        </label>
        <button type="submit" disabled={isSaving}>
          {isSaving ? 'Saving…' : 'Save'}
        </button>
        {success && <p className="form-success">Saved!</p>}
      </form>
    </section>
  )
}

function PasswordSection() {
  const { user } = useAuth()
  const [oldPassword, setOldPassword] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [isSaving, setIsSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState(false)

  if (!user?.has_usable_password) {
    return (
      <section>
        <h2>Password</h2>
        <p className="empty-state">You signed in with Google, so there's no password to change.</p>
      </section>
    )
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setError(null)
    setSuccess(false)
    if (newPassword !== confirmPassword) {
      setError('New passwords do not match.')
      return
    }
    setIsSaving(true)
    try {
      await changePassword(oldPassword, newPassword)
      setOldPassword('')
      setNewPassword('')
      setConfirmPassword('')
      setSuccess(true)
    } catch {
      setError('Could not change password. Check your current password.')
    } finally {
      setIsSaving(false)
    }
  }

  return (
    <section>
      <h2>Password</h2>
      <form onSubmit={handleSubmit}>
        <label>
          Current password
          <input
            type="password"
            value={oldPassword}
            onChange={(e) => setOldPassword(e.target.value)}
            required
          />
        </label>
        <label>
          New password
          <input
            type="password"
            value={newPassword}
            onChange={(e) => setNewPassword(e.target.value)}
            required
            minLength={8}
          />
        </label>
        <label>
          Confirm new password
          <input
            type="password"
            value={confirmPassword}
            onChange={(e) => setConfirmPassword(e.target.value)}
            required
            minLength={8}
          />
        </label>
        {error && <p className="form-error">{error}</p>}
        <button type="submit" disabled={isSaving}>
          {isSaving ? 'Saving…' : 'Change password'}
        </button>
        {success && <p className="form-success">Password changed!</p>}
      </form>
    </section>
  )
}

function NotificationsSection() {
  const { isSupported, permission, isSubscribed, isLoading, needsInstallOnIOS, enable, disable } =
    usePushSubscription()

  return (
    <section>
      <h2>Notifications</h2>
      {!isSupported && <p className="empty-state">Not supported in this browser.</p>}
      {isSupported && needsInstallOnIOS && (
        <p className="empty-state">Add this app to your Home Screen first to enable this on iOS.</p>
      )}
      {isSupported && !needsInstallOnIOS && permission === 'denied' && (
        <p className="empty-state">
          Notifications are blocked. Re-enable them in your browser's site settings.
        </p>
      )}
      {isSupported && !needsInstallOnIOS && permission !== 'denied' && (
        <button onClick={isSubscribed ? disable : enable} disabled={isLoading}>
          {isSubscribed ? 'Disable daily reminders' : 'Enable daily reminders (6pm)'}
        </button>
      )}
    </section>
  )
}

function ThemeSection() {
  return (
    <section>
      <h2>Theme</h2>
      <ThemePicker />
    </section>
  )
}

export function ProfilePage() {
  return (
    <div className="profile-page">
      <h1>Profile</h1>
      <AccountSection />
      <PasswordSection />
      <NotificationsSection />
      <ThemeSection />
    </div>
  )
}
