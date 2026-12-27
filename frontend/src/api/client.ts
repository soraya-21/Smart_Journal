import axios from 'axios'

const baseURL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000/api'

export const apiClient = axios.create({ baseURL })

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

let refreshPromise: Promise<string> | null = null

async function refreshAccessToken(): Promise<string> {
  const refresh = localStorage.getItem('refresh_token')
  if (!refresh) {
    throw new Error('No refresh token available')
  }
  const response = await axios.post(`${baseURL}/auth/refresh/`, { refresh })
  const access = response.data.access as string
  localStorage.setItem('access_token', access)
  return access
}

apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config
    // A 401 from login/register/google means bad credentials, not an expired session:
    // let the page show the error instead of refreshing and reloading.
    const isAuthRequest = /\/auth\/(login|register|google)\/?$/.test(originalRequest?.url ?? '')
    if (error.response?.status === 401 && !originalRequest._retry && !isAuthRequest) {
      originalRequest._retry = true
      try {
        refreshPromise ??= refreshAccessToken()
        const access = await refreshPromise
        refreshPromise = null
        originalRequest.headers.Authorization = `Bearer ${access}`
        return apiClient(originalRequest)
      } catch (refreshError) {
        refreshPromise = null
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        window.location.href = '/login'
        return Promise.reject(refreshError)
      }
    }
    return Promise.reject(error)
  }
)
