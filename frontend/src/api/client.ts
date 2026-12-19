import type { DecisionResponse, HealthResponse, MesurePayload } from "../types/api";

const API_BASE_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export class ApiError extends Error {
  status: number;

  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

export async function fetchHealth(
  fetcher: typeof fetch = fetch
): Promise<HealthResponse> {
  const res = await fetcher(`${API_BASE_URL}/health`);
  if (!res.ok) {
    throw new ApiError(res.status, `Health check failed: ${res.status}`);
  }
  return res.json();
}

export async function evaluateDecision(
  payload: MesurePayload,
  apiKey: string,
  debitPompeLMin = 30.0,
  fetcher: typeof fetch = fetch
): Promise<DecisionResponse> {
  const res = await fetcher(
    `${API_BASE_URL}/decisions/evaluate?debit_pompe_l_min=${encodeURIComponent(debitPompeLMin)}`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-API-Key": apiKey,
      },
      body: JSON.stringify(payload),
    }
  );
  if (!res.ok) {
    throw new ApiError(res.status, `Decision request failed: ${res.status}`);
  }
  return res.json();
}