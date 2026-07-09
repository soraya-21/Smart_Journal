import { apiClient } from './client'

export async function subscribe(subscription: PushSubscriptionJSON): Promise<void> {
  await apiClient.post('/notifications/subscribe/', subscription)
}

export async function unsubscribe(endpoint: string): Promise<void> {
  await apiClient.delete('/notifications/unsubscribe/', { data: { endpoint } })
}
