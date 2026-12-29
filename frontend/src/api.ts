export async function api<T = unknown>(path: string, method = 'GET', body?: unknown): Promise<T> {
  const res = await fetch((import.meta.env.VITE_ROOT || '/') + 'api/v1/' + path, { method, headers: { 'Content-Type': 'application/json', 'X-Orbit': '1' }, body: body ? JSON.stringify(body) : undefined })
  const json = await res.json().catch(() => ({}))
  if (!res.ok) throw new Error(json.error || 'The server did not respond. Try again.')
  return json as T
}
