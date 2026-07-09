import { Link } from 'react-router-dom'

interface ThemeListProps {
  themes: { theme: string; count: number }[]
}

export function ThemeList({ themes }: ThemeListProps) {
  if (themes.length === 0) {
    return <p className="empty-state">No recurring themes detected yet.</p>
  }

  return (
    <ul className="theme-list">
      {themes.map((t) => (
        <li key={t.theme}>
          <Link to={`/notes?theme=${encodeURIComponent(t.theme)}`}>
            <span>{t.theme}</span>
            <span className="theme-count">{t.count}</span>
          </Link>
        </li>
      ))}
    </ul>
  )
}
