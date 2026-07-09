import { useTheme, type ThemeName } from '../hooks/useTheme'

const THEMES: { name: ThemeName; label: string; swatches: string[] }[] = [
  { name: 'tropical', label: 'Tropical', swatches: ['#14B8A6', '#FBBF24', '#FB7185'] },
  { name: 'ocean', label: 'Ocean Blue', swatches: ['#2563EB', '#0EA5E9', '#F59E0B'] },
]

export function ThemePicker() {
  const { theme, setTheme } = useTheme()

  return (
    <div className="theme-picker">
      {THEMES.map((t) => (
        <button
          key={t.name}
          type="button"
          className={`theme-picker__option${theme === t.name ? ' theme-picker__option--active' : ''}`}
          onClick={() => setTheme(t.name)}
        >
          <span className="theme-picker__swatches">
            {t.swatches.map((color) => (
              <span
                key={color}
                className="theme-picker__swatch"
                style={{ backgroundColor: color }}
              />
            ))}
          </span>
          {t.label}
        </button>
      ))}
    </div>
  )
}
