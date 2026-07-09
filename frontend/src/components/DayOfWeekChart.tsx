import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

interface DayOfWeekChartProps {
  data: Record<string, number>
}

export function DayOfWeekChart({ data }: DayOfWeekChartProps) {
  const entries = Object.entries(data).map(([day, mood_score]) => ({ day, mood_score }))

  if (entries.length === 0) {
    return <p className="empty-state">Not enough data yet to show day-of-week trends.</p>
  }

  return (
    <ResponsiveContainer width="100%" height={220}>
      <BarChart data={entries}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="day" />
        <YAxis domain={[-1, 1]} />
        <Tooltip />
        <Bar dataKey="mood_score" fill="#22c55e" />
      </BarChart>
    </ResponsiveContainer>
  )
}
