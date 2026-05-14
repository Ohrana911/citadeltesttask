import axios, { isAxiosError } from 'axios'

const baseURL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export const api = axios.create({
  baseURL,
  headers: { 'Content-Type': 'application/json' },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export function apiErrorMessage(err: unknown): string {
  if (isAxiosError(err)) {
    const data = err.response?.data as Record<string, unknown> | undefined
    if (data?.detail && typeof data.detail === 'string') return data.detail
    if (data && typeof data === 'object') {
      const parts: string[] = []
      for (const [k, v] of Object.entries(data)) {
        if (Array.isArray(v)) parts.push(`${k}: ${v.join(', ')}`)
        else if (typeof v === 'string') parts.push(`${k}: ${v}`)
      }
      if (parts.length) return parts.join('; ')
    }
    return err.message || 'Ошибка запроса'
  }
  return 'Неизвестная ошибка'
}