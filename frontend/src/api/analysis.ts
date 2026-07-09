import { apiClient } from './client'
import type { AnalysisStatus } from './entries'

export interface WeeklyInsight {
  id: number
  period_start: string
  period_end: string
  narrative: string
  llm_patterns: { theme: string; description: string }[]
  stats_summary: Record<string, unknown>
  entry_count: number
  status: AnalysisStatus
  error_message: string
  created_at: string
}

export interface DashboardData {
  mood_over_time: { date: string; mood_score: number }[]
  top_themes: { theme: string; count: number }[]
  day_of_week_stats: Record<string, number>
  latest_insight: WeeklyInsight | null
}

export async function fetchDashboard(range = '90d'): Promise<DashboardData> {
  const response = await apiClient.get<DashboardData>('/analysis/dashboard/', {
    params: { range },
  })
  return response.data
}

export async function listWeeklyInsights(): Promise<WeeklyInsight[]> {
  const response = await apiClient.get<WeeklyInsight[]>('/analysis/insights/')
  return response.data
}

export async function fetchLatestInsight(): Promise<WeeklyInsight | null> {
  const response = await apiClient.get<WeeklyInsight | null>('/analysis/insights/latest/')
  return response.data
}
