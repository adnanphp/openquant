import { cookies } from "next/headers";

const API_BASE = process.env.API_BASE_URL ?? "http://localhost:8000";

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export async function loginRequest(username: string, password: string): Promise<TokenResponse> {
  const res = await fetch(`${API_BASE}/api/v1/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({ username, password }),
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Invalid credentials");
  return res.json();
}

export async function registerRequest(username: string, email: string, password: string) {
  const res = await fetch(`${API_BASE}/api/v1/auth/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, email, password }),
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Registration failed");
  return res.json();
}

export async function getAccessToken(): Promise<string | null> {
  const store = await cookies();
  return store.get("oq_access_token")?.value ?? null;
}
