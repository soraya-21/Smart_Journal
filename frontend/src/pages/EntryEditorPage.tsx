import { useEffect, useState } from 'react'
import { useLocation, useParams } from 'react-router-dom'
import { NotebookDoodle } from '../components/illustrations/NotebookDoodle'
import { useCreateEntry, useDeleteEntry, useEntries, useUpdateEntry } from '../hooks/useEntries'
import type { JournalEntry } from '../api/entries'
import { todayISO } from '../utils/date'

function EntryCard({ entry }: { entry: JournalEntry }) {
  const updateEntry = useUpdateEntry()
  const deleteEntry = useDeleteEntry()
  const [isEditing, setIsEditing] = useState(false)
  const [content, setContent] = useState(entry.content)

  function handleSave() {
    updateEntry.mutate({ id: entry.id, content }, { onSuccess: () => setIsEditing(false) })
  }

  function handleDelete() {
    if (window.confirm('Delete this entry? This cannot be undone.')) {
      deleteEntry.mutate(entry.id)
    }
  }

  const analysis = entry.analysis

  return (
    <div className="entry-card" id={`entry-${entry.id}`}>
      {isEditing ? (
        <>
          <textarea rows={6} value={content} onChange={(e) => setContent(e.target.value)} />
          <div className="entry-card__actions">
            <button onClick={handleSave} disabled={updateEntry.isPending || !content.trim()}>
              {updateEntry.isPending ? 'Saving…' : 'Save'}
            </button>
            <button
              onClick={() => {
                setContent(entry.content)
                setIsEditing(false)
              }}
            >
              Cancel
            </button>
          </div>
        </>
      ) : (
        <>
          <p>{entry.content}</p>
          <div className="entry-card__actions">
            <button onClick={() => setIsEditing(true)}>Edit</button>
            <button onClick={handleDelete} disabled={deleteEntry.isPending}>
              Delete
            </button>
          </div>
        </>
      )}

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
    </div>
  )
}

export function EntryEditorPage() {
  const { date } = useParams<{ date?: string }>()
  const entryDate = date ?? todayISO()
  const { hash } = useLocation()

  const { data: entries, isLoading } = useEntries({ date_from: entryDate, date_to: entryDate })
  const createEntry = useCreateEntry()
  const [newContent, setNewContent] = useState('')

  useEffect(() => {
    if (!hash || isLoading) return
    const target = document.querySelector(hash)
    target?.scrollIntoView({ behavior: 'smooth', block: 'center' })
  }, [hash, isLoading, entries])

  function handleAddEntry() {
    createEntry.mutate(
      { entryDate, content: newContent },
      { onSuccess: () => setNewContent('') }
    )
  }

  return (
    <div className="entry-editor-page">
      <h1>{entryDate}</h1>
      {isLoading ? (
        <p>Loading…</p>
      ) : (
        <>
          {(!entries || entries.length === 0) && (
            <div className="entry-empty-state">
              <NotebookDoodle />
              <p>A blank page, all yours. Start writing whenever you're ready.</p>
            </div>
          )}

          {entries?.map((entry) => (
            <EntryCard key={entry.id} entry={entry} />
          ))}

          <div className="new-entry-composer">
            <textarea
              rows={8}
              value={newContent}
              onChange={(e) => setNewContent(e.target.value)}
              placeholder="What's on your mind today? Start writing…"
            />
            <button
              onClick={handleAddEntry}
              disabled={createEntry.isPending || !newContent.trim()}
            >
              {createEntry.isPending ? 'Saving…' : 'Add entry'}
            </button>
          </div>
        </>
      )}
    </div>
  )
}
