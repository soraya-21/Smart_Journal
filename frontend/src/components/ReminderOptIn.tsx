import { usePushSubscription } from '../hooks/usePushSubscription'

export function ReminderOptIn() {
  const { isSupported, permission, isSubscribed, isLoading, needsInstallOnIOS, enable } =
    usePushSubscription()

  if (!isSupported || isSubscribed) return null

  if (needsInstallOnIOS) {
    return (
      <div className="reminder-opt-in">
        <p>Add this app to your Home Screen first to enable daily reminders on iOS.</p>
      </div>
    )
  }

  if (permission === 'denied') {
    return (
      <div className="reminder-opt-in">
        <p>Notifications are blocked. Re-enable them in your browser's site settings.</p>
      </div>
    )
  }

  return (
    <div className="reminder-opt-in">
      <button onClick={enable} disabled={isLoading}>
        Enable daily reminders (6pm)
      </button>
    </div>
  )
}
