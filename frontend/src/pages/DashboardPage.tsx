import { CloudPuff } from '../components/illustrations/CloudPuff'
import { SproutBadge } from '../components/illustrations/SproutBadge'
import { DayOfWeekChart } from '../components/DayOfWeekChart'
import { InsightCard } from '../components/InsightCard'
import { MoodChart } from '../components/MoodChart'
import { QuickEntryForm } from '../components/QuickEntryForm'
import { ReminderOptIn } from '../components/ReminderOptIn'
import { ThemeList } from '../components/ThemeList'
import { useDashboard } from '../hooks/useDashboard'

export function DashboardPage() {
  const { data, isLoading } = useDashboard()

  if (isLoading || !data) {
    return <p>Loading dashboard…</p>
  }

  return (
    <div className="dashboard-page">
      <div className="dashboard-header">
        <div className="dashboard-header__cloud">
          <CloudPuff />
        </div>
        <h1>Dashboard</h1>
      </div>

      <ReminderOptIn />

      <section>
        <h2 className="section-heading">
          <SproutBadge /> Write something
        </h2>
        <QuickEntryForm />
      </section>

      <section>
        <h2 className="section-heading">
          <SproutBadge /> Mood over time
        </h2>
        <MoodChart data={data.mood_over_time} />
      </section>

      <section>
        <h2 className="section-heading">
          <SproutBadge /> Mood by day of week
        </h2>
        <DayOfWeekChart data={data.day_of_week_stats} />
      </section>

      <section>
        <h2 className="section-heading">
          <SproutBadge /> Recurring themes
        </h2>
        <ThemeList themes={data.top_themes} />
      </section>

      <section>
        <h2 className="section-heading">
          <SproutBadge /> Latest insight
        </h2>
        <InsightCard insight={data.latest_insight} />
      </section>
    </div>
  )
}
