import { useQuery } from '@tanstack/react-query'
import { fetchDashboard } from '../api/analysis'

export function useDashboard(range = '90d') {
  return useQuery({
    queryKey: ['dashboard', range],
    queryFn: () => fetchDashboard(range),
    staleTime: 60_000,
    // Analysis finishes asynchronously in the background (Celery), so keep polling
    // while the dashboard is open to pick up newly-completed analyses without a
    // manual page reload.
    refetchInterval: 8000,
  })
}
