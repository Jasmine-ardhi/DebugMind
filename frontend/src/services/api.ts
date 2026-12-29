import type { Health } from '../types/health'

export async function getHealth(): Promise<Health> {
  const response = await fetch('/api/health')
  // 503 is a valid answer here: the API is up but the database is not
  if (!response.ok && response.status !== 503) {
    throw new Error(`Health check failed: ${response.status}`)
  }
  return response.json()
}
