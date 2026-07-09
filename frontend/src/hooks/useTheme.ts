import { useEffect, useState } from 'react'

export type ThemeName = 'tropical' | 'ocean'

const STORAGE_KEY = 'theme'

function applyTheme(theme: ThemeName) {
  document.documentElement.setAttribute('data-theme', theme)
}

export function useTheme() {
  const [theme, setThemeState] = useState<ThemeName>(
    () => (localStorage.getItem(STORAGE_KEY) as ThemeName | null) ?? 'tropical'
  )

  useEffect(() => {
    applyTheme(theme)
  }, [theme])

  function setTheme(next: ThemeName) {
    localStorage.setItem(STORAGE_KEY, next)
    setThemeState(next)
  }

  return { theme, setTheme }
}
