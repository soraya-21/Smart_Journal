import { useEffect, useState } from 'react'
import { subscribe as subscribeRequest, unsubscribe as unsubscribeRequest } from '../api/notifications'

function urlBase64ToUint8Array(base64String: string): Uint8Array<ArrayBuffer> {
  const padding = '='.repeat((4 - (base64String.length % 4)) % 4)
  const base64 = (base64String + padding).replace(/-/g, '+').replace(/_/g, '/')
  const rawData = atob(base64)
  const output = new Uint8Array(rawData.length)
  for (let i = 0; i < rawData.length; i++) {
    output[i] = rawData.charCodeAt(i)
  }
  return output
}

function isIOS(): boolean {
  return /iPad|iPhone|iPod/.test(navigator.userAgent)
}

function isStandalone(): boolean {
  return (
    window.matchMedia('(display-mode: standalone)').matches ||
    (navigator as unknown as { standalone?: boolean }).standalone === true
  )
}

export type PushPermissionState = 'default' | 'granted' | 'denied'

export function usePushSubscription() {
  const isSupported = 'serviceWorker' in navigator && 'PushManager' in window
  const [permission, setPermission] = useState<PushPermissionState>(
    isSupported ? Notification.permission : 'denied'
  )
  const [isSubscribed, setIsSubscribed] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const needsInstallOnIOS = isIOS() && !isStandalone()

  useEffect(() => {
    if (!isSupported) return
    navigator.serviceWorker.register('/sw.js').then(async (registration) => {
      const existing = await registration.pushManager.getSubscription()
      setIsSubscribed(existing !== null)
    })
  }, [isSupported])

  async function enable() {
    setIsLoading(true)
    try {
      const result = await Notification.requestPermission()
      setPermission(result)
      if (result !== 'granted') return

      const registration = await navigator.serviceWorker.ready
      const subscription = await registration.pushManager.subscribe({
        userVisibleOnly: true,
        applicationServerKey: urlBase64ToUint8Array(import.meta.env.VITE_VAPID_PUBLIC_KEY),
      })
      await subscribeRequest(subscription.toJSON() as PushSubscriptionJSON)
      setIsSubscribed(true)
    } finally {
      setIsLoading(false)
    }
  }

  async function disable() {
    setIsLoading(true)
    try {
      const registration = await navigator.serviceWorker.ready
      const subscription = await registration.pushManager.getSubscription()
      if (subscription) {
        await unsubscribeRequest(subscription.endpoint)
        await subscription.unsubscribe()
      }
      setIsSubscribed(false)
    } finally {
      setIsLoading(false)
    }
  }

  return { isSupported, permission, isSubscribed, isLoading, needsInstallOnIOS, enable, disable }
}
