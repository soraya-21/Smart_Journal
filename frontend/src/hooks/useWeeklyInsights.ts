import { useQuery } from '@tanstack/react-query'
import { fetchLatestInsight, listWeeklyInsights } from '../api/analysis'

export function useWeeklyInsights() {
  return useQuery({
    queryKey: ['weekly-insights'],
    queryFn: listWeeklyInsights,
  })
}

export function useLatestInsight() {
  return useQuery({
    queryKey: ['weekly-insights', 'latest'],
    queryFn: fetchLatestInsight,
  })
}
