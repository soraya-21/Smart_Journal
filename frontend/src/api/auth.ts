import { apiClient } from './client'

export interface User {
  id: number
  email: string
  timezone: string
  created_at: string
  has_usable_password: boolean
}

export interface AuthTokens {
  access: string
  refresh: string
}

export async function login(email: string, password: string): Promise<AuthTokens> {
  const response = await apiClient.post<AuthTokens>('/auth/login/', { email, password })
  return response.data
}

export async function register(
  email: string,
  password: string
): Promise<AuthTokens & { user: User }> {
  const response = await apiClient.post('/auth/register/', { email, password })
  return response.data
}

export async function fetchMe(): Promise<User> {
  const response = await apiClient.get<User>('/auth/me/')
  return response.data
}

export async function googleLogin(idToken: string): Promise<AuthTokens & { user: User }> {
  const response = await apiClient.post('/auth/google/', { id_token: idToken })
  return response.data
}

export async function updateProfile(timezone: string): Promise<User> {
  const response = await apiClient.patch<User>('/auth/me/', { timezone })
  return response.data
}

export async function changePassword(oldPassword: string, newPassword: string): Promise<void> {
  await apiClient.post('/auth/change-password/', {
    old_password: oldPassword,
    new_password: newPassword,
  })
}
