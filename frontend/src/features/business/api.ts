// Talks to the backend's Business APIs

const API = process.env.NEXT_PUBLIC_API_URL ?? 'http://127.0.0.1:8000'
const URL_BASE = `${API}/api/v1/businesses`

export type Business = {
  id: number
  founder_id: number
  business_name: string
  description: string | null
  industry: string | null
  website: string | null
  location: string | null
  cin: string | null
  gstin: string | null
}

export type BusinessInput = {
  business_name: string
  description?: string
  industry?: string
  website?: string
  location?: string
  cin?: string
  gstin?: string
}

async function request<T>(url: string, options: RequestInit = {}, token?: string): Promise<T> {
  const response = await fetch(url, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? {Authorization: `Bearer ${token}`} : {}),
    },
  })
  const data = await response.json().catch(() => ({}))

  if (!response.ok) {
    throw new Error(
      typeof data.detail === 'string' ? data.detail : 'Please check the business details.',
    )
  }
  return data as T
}

// The backend rejects empty text for CIN and GSTIN, so blank boxes are sent as null
function clean(input: Partial<BusinessInput>) {
  return Object.fromEntries(
    Object.entries(input).map(([key, value]) => [key, value?.trim() || null]),
  )
}

export const listBusinesses = (skip = 0, limit = 100) =>
  request<Business[]>(`${URL_BASE}/?skip=${skip}&limit=${limit}`)

export const getBusiness = (id: number) => request<Business>(`${URL_BASE}/${id}`)

export async function listMyBusinesses(token: string): Promise<Business[]> {
  try {
    return await request<Business[]>(`${URL_BASE}/my`, {}, token)
  } catch (error) {
    // No founder profile yet means no businesses yet
    if ((error as Error).message === 'Founder profile not found') return []
    throw error
  }
}

export const createBusiness = (token: string, input: BusinessInput) =>
  request<Business>(`${URL_BASE}/`, {method: 'POST', body: JSON.stringify(clean(input))}, token)

export const updateBusiness = (token: string, id: number, input: Partial<BusinessInput>) =>
  request<Business>(`${URL_BASE}/${id}`, {method: 'PATCH', body: JSON.stringify(clean(input))}, token)
