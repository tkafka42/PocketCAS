import { ref } from 'vue'

/** true, sobald der Server 401 meldet: Der Login-Dialog hört darauf. */
export const loginRequired = ref(false)

/** Fehler der API mit Code und deutscher Meldung (Form { code, message } vom Server). */
export class ApiError extends Error {
  constructor(status, code, message, details = {}) {
    super(message)
    this.status = status
    this.code = code
    this.details = details
  }

  /** Netzwerk- statt Serverfehler: Der Auftrag darf später wiederholt werden. */
  get isNetwork() {
    return this.status === 0
  }
}

const NETWORK_MESSAGE = 'Der Server ist nicht erreichbar. Prüfe die Verbindung.'

/**
 * Ruft die PocketCAS-API auf. Sendet und empfängt JSON, außer `body` ist FormData.
 * @returns {Promise<any>} die Antwort als Objekt (bei 204: null)
 */
export async function api(path, { method = 'GET', body, query, signal } = {}) {
  const url = new URL(`/api${path}`, window.location.origin)
  for (const [key, value] of Object.entries(query ?? {})) {
    if (value !== undefined && value !== null && value !== '') url.searchParams.set(key, value)
  }
  const isForm = body instanceof FormData
  let response
  try {
    response = await fetch(url, {
      method,
      credentials: 'same-origin',
      headers: body && !isForm ? { 'Content-Type': 'application/json' } : undefined,
      body: body === undefined ? undefined : isForm ? body : JSON.stringify(body),
      signal,
    })
  } catch (error) {
    if (error.name === 'AbortError') throw error
    throw new ApiError(0, 'NETWORK', NETWORK_MESSAGE)
  }

  if (response.status === 204) return null
  const data = await response.json().catch(() => null)
  if (response.ok) return data

  if (response.status === 401 && data?.code === 'UNAUTHORIZED') loginRequired.value = true
  // 502/503/504 vom Proxy ohne JSON: Server läuft nicht
  if (!data?.code) throw new ApiError(response.status >= 502 ? 0 : response.status, 'NETWORK', NETWORK_MESSAGE)
  const { code, message, ...details } = data
  throw new ApiError(response.status, code, message, details)
}
