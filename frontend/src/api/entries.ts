import { apiClient } from './client'

export type AnalysisStatus = 'pending' | 'done' | 'failed'

export interface MoodAnalysis {
  mood_score: number | null
  emotions: Record<string, number>
  themes: string[]
  summary: string
  status: AnalysisStatus
  error_message: string
  analyzed_at: string | null
}

export interface JournalEntry {
  id: number
  entry_date: string
  content: string
  analysis: MoodAnalysis | null
  created_at: string
  updated_at: string
}

export async function listEntries(params?: {
  date_from?: string
  date_to?: string
  theme?: string
}): Promise<JournalEntry[]> {
  const response = await apiClient.get<JournalEntry[]>('/journal/entries/', { params })
  return response.data
}

export async function getEntry(id: number): Promise<JournalEntry> {
  const response = await apiClient.get<JournalEntry>(`/journal/entries/${id}/`)
  return response.data
}

export async function createEntry(entryDate: string, content: string): Promise<JournalEntry> {
  const response = await apiClient.post<JournalEntry>('/journal/entries/', {
    entry_date: entryDate,
    content,
  })
  return response.data
}

export async function updateEntry(id: number, content: string): Promise<JournalEntry> {
  const response = await apiClient.patch<JournalEntry>(`/journal/entries/${id}/`, { content })
  return response.data
}

export async function deleteEntry(id: number): Promise<void> {
  await apiClient.delete(`/journal/entries/${id}/`)
}
