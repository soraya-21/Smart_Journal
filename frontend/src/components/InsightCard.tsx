import type { WeeklyInsight } from '../api/analysis'

export function InsightCard({ insight }: { insight: WeeklyInsight | null | undefined }) {
  if (!insight) {
    return <p className="empty-state">No weekly insight yet. Check back after your first week of entries.</p>
  }

  if (insight.status === 'pending') {
    return <p className="empty-state">Generating this week's insight…</p>
  }

  if (insight.status === 'failed') {
    return <p className="empty-state">Couldn't generate an insight for this period.</p>
  }

  return (
    <div className="insight-card">
      <p className="insight-period">
        {insight.period_start} – {insight.period_end}
      </p>
      <p>{insight.narrative}</p>
      {insight.llm_patterns.length > 0 && (
        <ul>
          {insight.llm_patterns.map((p) => (
            <li key={p.theme}>
              <strong>{p.theme}:</strong> {p.description}
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
