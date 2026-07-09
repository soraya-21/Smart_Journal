import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useEntries } from '../hooks/useEntries'
import { toLocalISODate } from '../utils/date'

export function CalendarGrid() {
  const [monthCursor, setMonthCursor] = useState(() => new Date())
  const navigate = useNavigate()

  const year = monthCursor.getFullYear()
  const month = monthCursor.getMonth()

  const firstDay = new Date(year, month, 1)
  const lastDay = new Date(year, month + 1, 0)

  const { data: entries } = useEntries({
    date_from: toLocalISODate(firstDay),
    date_to: toLocalISODate(lastDay),
  })

  const entryDates = useMemo(() => new Set(entries?.map((e) => e.entry_date)), [entries])

  const leadingBlanks = (firstDay.getDay() + 6) % 7 // Monday-first grid
  const days = Array.from({ length: lastDay.getDate() }, (_, i) => i + 1)

  return (
    <div className="calendar-grid">
      <div className="calendar-header">
        <button onClick={() => setMonthCursor(new Date(year, month - 1, 1))}>‹</button>
        <span>
          {monthCursor.toLocaleString('default', { month: 'long', year: 'numeric' })}
        </span>
        <button onClick={() => setMonthCursor(new Date(year, month + 1, 1))}>›</button>
      </div>
      <div className="calendar-days">
        {Array.from({ length: leadingBlanks }).map((_, i) => (
          <div key={`blank-${i}`} className="calendar-cell empty" />
        ))}
        {days.map((day) => {
          const date = new Date(year, month, day)
          const iso = toLocalISODate(date)
          const hasEntry = entryDates.has(iso)
          return (
            <button
              key={iso}
              className={`calendar-cell${hasEntry ? ' has-entry' : ''}`}
              onClick={() => navigate(`/entries/${iso}`)}
            >
              {day}
            </button>
          )
        })}
      </div>
    </div>
  )
}
