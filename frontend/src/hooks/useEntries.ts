import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { createEntry, deleteEntry, listEntries, updateEntry, type JournalEntry } from '../api/entries'

export function useEntries(params?: { date_from?: string; date_to?: string; theme?: string }) {
  return useQuery({
    queryKey: ['entries', params],
    queryFn: () => listEntries(params),
    refetchInterval: (query) => {
      const entries = query.state.data as JournalEntry[] | undefined
      return entries?.some((e) => e.analysis?.status === 'pending') ? 3000 : false
    },
  })
}

export function useCreateEntry() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ entryDate, content }: { entryDate: string; content: string }) =>
      createEntry(entryDate, content),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['entries'] })
      queryClient.invalidateQueries({ queryKey: ['dashboard'] })
    },
  })
}

export function useUpdateEntry() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, content }: { id: number; content: string }) => updateEntry(id, content),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['entries'] })
      queryClient.invalidateQueries({ queryKey: ['dashboard'] })
    },
  })
}

export function useDeleteEntry() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: number) => deleteEntry(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['entries'] })
      queryClient.invalidateQueries({ queryKey: ['dashboard'] })
    },
  })
}
