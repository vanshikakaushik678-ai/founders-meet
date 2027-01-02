
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL;

if (!API_BASE_URL) {
  throw new Error("NEXT_PUBLIC_API_URL is not configured");
}

// ==================== USER ====================

export interface User {
  id: number;
  full_name: string;
  email: string;
  role: string;
  is_active: boolean;
  is_verified: boolean;
  created_at: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
}

// ==================== FOUNDER PROFILE ====================

export interface FounderProfile {
  id: number;
  user_id: number;
  headline: string | null;
  bio: string | null;
  location: string | null;
  experience_years: number | null;
  profile_image: string | null;
}

export interface FounderProfilePayload {
  headline?: string | null;
  bio?: string | null;
  location?: string | null;
  experience_years?: number | null;
  profile_image?: string | null;
}

// ==================== COMMON API REQUEST ====================

async function apiRequest<T>(
  endpoint: string,
  options: RequestInit = {},
): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
  });

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    const message =
      data?.detail ||
      data?.message ||
      `Request failed with status ${response.status}`;

    throw new Error(
      typeof message === "string"
        ? message
        : "Something went wrong",
    );
  }

  return data as T;
}

// ==================== AUTH APIs ====================

export async function registerUser(payload: {
  full_name: string;
  email: string;
  password: string;
}): Promise<User> {
  return apiRequest<User>("/api/v1/auth/register", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function loginUser(payload: {
  email: string;
  password: string;
}): Promise<LoginResponse> {
  return apiRequest<LoginResponse>("/api/v1/auth/login", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function getCurrentUser(
  token: string,
): Promise<User> {
  return apiRequest<User>("/api/v1/auth/me", {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
}

// ==================== FOUNDER PROFILE APIs ====================

// Get logged-in founder profile
export async function getMyFounderProfile(
  token: string,
): Promise<FounderProfile> {
  return apiRequest<FounderProfile>("/api/v1/founders/me", {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
}

// Create founder profile
export async function createFounderProfile(
  token: string,
  payload: FounderProfilePayload,
): Promise<FounderProfile> {
  return apiRequest<FounderProfile>("/api/v1/founders/", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify(payload),
  });
}

// Update existing founder profile
export async function updateFounderProfile(
  token: string,
  payload: FounderProfilePayload,
): Promise<FounderProfile> {
  return apiRequest<FounderProfile>("/api/v1/founders/me", {
    method: "PATCH",
    headers: {
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify(payload),
  });
}
