import { useState, type FormEvent } from 'react'
import { useCreateEntry, useEntries } from '../hooks/useEntries'
import { todayISO } from '../utils/date'

export function QuickEntryForm() {
  const [entryDate, setEntryDate] = useState(todayISO())
  const [content, setContent] = useState('')
  const [lastEntryId, setLastEntryId] = useState<number | null>(null)
  const createEntry = useCreateEntry()

  const { data: entries } = useEntries({ date_from: entryDate, date_to: entryDate })
  const lastEntry = entries?.find((e) => e.id === lastEntryId)
  const analysis = lastEntry?.analysis

  function handleSubmit(e: FormEvent) {
    e.preventDefault()
    createEntry.mutate(
      { entryDate, content },
      {
        onSuccess: (entry) => {
          setContent('')
          setLastEntryId(entry.id)
        },
      }
    )
  }

  return (
    <form className="quick-entry-form" onSubmit={handleSubmit}>
      <input
        type="date"
        value={entryDate}
        max={todayISO()}
        onChange={(e) => {
          setEntryDate(e.target.value)
          setLastEntryId(null)
        }}
      />
      <textarea
        rows={4}
        value={content}
        onChange={(e) => setContent(e.target.value)}
        placeholder="What's on your mind today? Start writing…"
      />
      <div className="quick-entry-form__actions">
        <button type="submit" disabled={createEntry.isPending || !content.trim()}>
          {createEntry.isPending ? 'Saving…' : 'Add entry'}
        </button>
        {lastEntry && !analysis && <span className="quick-entry-form__saved">Saved!</span>}
      </div>

      {analysis && (
        <div className="analysis-panel">
          {analysis.status === 'pending' && <p>Analyzing your entry…</p>}
          {analysis.status === 'failed' && <p>Analysis failed: {analysis.error_message}</p>}
          {analysis.status === 'done' && (
            <>
              <p>Mood score: {analysis.mood_score?.toFixed(2)}</p>
              <p>{analysis.summary}</p>
              <p>Themes: {analysis.themes.join(', ') || 'None'}</p>
            </>
          )}
        </div>
      )}
    </form>
  )
}
