import { Link, useSearchParams } from 'react-router-dom'
import { useEntries } from '../hooks/useEntries'

function truncate(text: string, maxLength: number): string {
  return text.length > maxLength ? `${text.slice(0, maxLength).trimEnd()}…` : text
}

function formatTime(isoDateTime: string): string {
  return new Date(isoDateTime).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
}

export function NotesPage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const theme = searchParams.get('theme') ?? undefined
  const { data: entries, isLoading } = useEntries({ theme })

  return (
    <div className="notes-page">
      <h1>Notes</h1>
      {theme && (
        <p className="notes-filter">
          Filtered by theme: <strong>{theme}</strong>{' '}
          <button type="button" onClick={() => setSearchParams({})}>
            Clear
          </button>
        </p>
      )}
      {isLoading ? (
        <p>Loading…</p>
      ) : !entries || entries.length === 0 ? (
        <p className="empty-state">
          {theme
            ? 'No entries with this theme.'
            : 'No entries yet. Write your first one from the dashboard.'}
        </p>
      ) : (
        <ul className="notes-list">
          {entries.map((entry) => (
            <li key={entry.id}>
              <Link to={`/entries/${entry.entry_date}#entry-${entry.id}`}>
                <span className="notes-date">
                  {entry.entry_date} · {formatTime(entry.created_at)}
                </span>
                <p className="notes-preview">{truncate(entry.content, 140)}</p>
                {entry.analysis?.status === 'done' && (
                  <span className="notes-mood">
                    Mood: {entry.analysis.mood_score?.toFixed(2)}
                  </span>
                )}
              </Link>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
