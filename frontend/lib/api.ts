/**
 * SBaaS API Client
 * 
 * Provides typed API access to the Control Plane backend.
 * Handles authentication, error handling, and request/response transformation.
 */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"

export interface APIError {
  message: string
  code: string
  status: number
}

export interface APIResponse<T> {
  data: T | null
  error: APIError | null
  ok: boolean
}

async function fetchAPI<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<APIResponse<T>> {
  try {
    const token = typeof window !== "undefined" ? localStorage.getItem("sbaas_token") : null
    
    const headers: HeadersInit = {
      "Content-Type": "application/json",
      ...(token && { Authorization: `Bearer ${token}` }),
      ...options.headers,
    }

    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
      ...options,
      headers,
    })

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}))
      return {
        data: null,
        error: {
          message: errorData.detail || errorData.message || "Request failed",
          code: errorData.code || "UNKNOWN_ERROR",
          status: response.status,
        },
        ok: false,
      }
    }

    const data = await response.json()
    return { data, error: null, ok: true }
  } catch (error) {
    return {
      data: null,
      error: {
        message: error instanceof Error ? error.message : "Network error",
        code: "NETWORK_ERROR",
        status: 0,
      },
      ok: false,
    }
  }
}

// ============ Sandbox API ============

export interface Sandbox {
  id: string
  name: string
  status: "running" | "stopped" | "failed" | "pending"
  template: string
  isolationLevel: "L1" | "L2" | "L3" | "L4"
  cpuUsage: number
  memoryUsage: number
  createdAt: string
  agentCount: number
  config?: Record<string, unknown>
}

export interface CreateSandboxRequest {
  name: string
  description?: string
  template: string
  resources: {
    cpu: number
    memory: number
    disk: number
  }
  isolationLevel: "L1" | "L2" | "L3" | "L4"
}

export const sandboxAPI = {
  list: () => fetchAPI<Sandbox[]>("/api/v1/sandboxes"),
  
  get: (id: string) => fetchAPI<Sandbox>(`/api/v1/sandboxes/${id}`),
  
  create: (data: CreateSandboxRequest) =>
    fetchAPI<Sandbox>("/api/v1/sandboxes", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  
  start: (id: string) =>
    fetchAPI<Sandbox>(`/api/v1/sandboxes/${id}/start`, { method: "POST" }),
  
  stop: (id: string) =>
    fetchAPI<Sandbox>(`/api/v1/sandboxes/${id}/stop`, { method: "POST" }),
  
  delete: (id: string) =>
    fetchAPI<void>(`/api/v1/sandboxes/${id}`, { method: "DELETE" }),
}

// ============ Agent API ============

export interface Agent {
  id: string
  name: string
  type: "react" | "planner" | "graph"
  model: string
  tools: string[]
  lastActive: string
  successRate: number
  runs: number
  tokens: number
  sandbox: string
  systemPrompt?: string
}

export interface CreateAgentRequest {
  name: string
  type: "react" | "planner" | "graph"
  model: string
  tools: string[]
  systemPrompt?: string
  sandboxId?: string
}

export const agentAPI = {
  list: () => fetchAPI<Agent[]>("/api/v1/agents"),
  
  get: (id: string) => fetchAPI<Agent>(`/api/v1/agents/${id}`),
  
  create: (data: CreateAgentRequest) =>
    fetchAPI<Agent>("/api/v1/agents", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  
  update: (id: string, data: Partial<CreateAgentRequest>) =>
    fetchAPI<Agent>(`/api/v1/agents/${id}`, {
      method: "PATCH",
      body: JSON.stringify(data),
    }),
  
  delete: (id: string) =>
    fetchAPI<void>(`/api/v1/agents/${id}`, { method: "DELETE" }),
  
  deploy: (id: string, sandboxId: string) =>
    fetchAPI<void>(`/api/v1/agents/${id}/deploy`, {
      method: "POST",
      body: JSON.stringify({ sandbox_id: sandboxId }),
    }),
}

// ============ Run API ============

export interface ExecutionStep {
  id: string
  phase: "observe" | "think" | "plan" | "act" | "reflect"
  duration: number
  tokens: number
  status: "success" | "failed"
  thought?: string
  action?: string
  actionInput?: Record<string, unknown>
  actionOutput?: Record<string, unknown>
}

export interface Run {
  id: string
  sandboxId: string
  sandboxName: string
  agentId: string
  agentName: string
  status: "running" | "completed" | "failed"
  steps: number
  duration: number
  tokensUsed: number
  startedAt: string
  completedAt?: string
  goal?: string
  executionSteps?: ExecutionStep[]
}

export interface StartRunRequest {
  agentId: string
  sandboxId: string
  goal: string
  maxSteps?: number
}

export const runAPI = {
  list: (filters?: { status?: string; sandboxId?: string; agentId?: string }) => {
    const params = new URLSearchParams()
    if (filters?.status) params.set("status", filters.status)
    if (filters?.sandboxId) params.set("sandbox_id", filters.sandboxId)
    if (filters?.agentId) params.set("agent_id", filters.agentId)
    const query = params.toString()
    return fetchAPI<Run[]>(`/api/v1/runs${query ? `?${query}` : ""}`)
  },
  
  get: (id: string) => fetchAPI<Run>(`/api/v1/runs/${id}`),
  
  start: (data: StartRunRequest) =>
    fetchAPI<Run>("/api/v1/runs", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  
  stop: (id: string) =>
    fetchAPI<void>(`/api/v1/runs/${id}/stop`, { method: "POST" }),
  
  getTrace: (id: string) => fetchAPI<ExecutionStep[]>(`/api/v1/runs/${id}/trace`),
}

// ============ Template API ============

export interface Template {
  id: string
  name: string
  icon: string
  description: string
  actions: string[]
  difficulty: "beginner" | "intermediate" | "advanced"
  category: string
}

export const templateAPI = {
  list: () => fetchAPI<Template[]>("/api/v1/templates"),
  get: (id: string) => fetchAPI<Template>(`/api/v1/templates/${id}`),
}

// ============ Auth API ============

export interface User {
  id: string
  email: string
  name: string
  role: "admin" | "developer" | "viewer"
  avatar?: string
}

export interface LoginResponse {
  token: string
  user: User
}

export const authAPI = {
  login: (email: string, password: string) =>
    fetchAPI<LoginResponse>("/api/v1/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }),
  
  logout: () => {
    if (typeof window !== "undefined") {
      localStorage.removeItem("sbaas_token")
    }
    return fetchAPI<void>("/api/v1/auth/logout", { method: "POST" })
  },
  
  me: () => fetchAPI<User>("/api/v1/auth/me"),
  
  refreshToken: () => fetchAPI<{ token: string }>("/api/v1/auth/refresh", { method: "POST" }),
}

// ============ Metrics API ============

export interface MetricsData {
  avgResponseTime: number
  errorRate: number
  throughput: number
  activeSessions: number
  timeSeries: Array<{
    time: string
    avgTime: number
    errorRate: number
    throughput: number
  }>
  toolExecutions: Array<{
    tool: string
    executions: number
  }>
}

export const metricsAPI = {
  getDashboard: (timeRange: "1h" | "24h" | "7d" | "30d" = "24h") =>
    fetchAPI<MetricsData>(`/api/v1/metrics/dashboard?range=${timeRange}`),
  
  getHealth: () => fetchAPI<{ status: string; services: Record<string, string> }>("/api/v1/health"),
}

// ============ Export all APIs ============

export const api = {
  sandboxes: sandboxAPI,
  agents: agentAPI,
  runs: runAPI,
  templates: templateAPI,
  auth: authAPI,
  metrics: metricsAPI,
}

export default api
