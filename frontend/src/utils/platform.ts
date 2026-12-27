import { Capacitor } from '@capacitor/core'

export const isNativeApp = Capacitor.isNativePlatform()

// Google Identity Services only works in a real browser (not in the Capacitor WebView,
// where it opens Chrome) and needs a configured OAuth client ID.
export const googleSignInAvailable =
  Boolean(import.meta.env.VITE_GOOGLE_CLIENT_ID) && !isNativeApp
