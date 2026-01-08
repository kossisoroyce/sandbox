/**
 * Shared Constants
 * 
 * Centralized constants for consistent styling and configuration.
 */

// ============ Status Colors ============

export const STATUS_COLORS = {
  running: "bg-primary/10 text-primary border-primary/20",
  completed: "bg-success/10 text-success border-success/20",
  success: "bg-success/10 text-success border-success/20",
  stopped: "bg-muted text-muted-foreground border-muted",
  failed: "bg-destructive/10 text-destructive border-destructive/20",
  error: "bg-destructive/10 text-destructive border-destructive/20",
  pending: "bg-warning/10 text-warning border-warning/20",
  warning: "bg-warning/10 text-warning border-warning/20",
} as const

// ============ Role Colors ============

export const ROLE_COLORS = {
  admin: "bg-destructive/10 text-destructive border-destructive/20",
  developer: "bg-primary/10 text-primary border-primary/20",
  viewer: "bg-muted text-muted-foreground border-muted",
} as const

// ============ Agent Type Colors ============

export const AGENT_TYPE_COLORS = {
  react: "bg-primary/10 text-primary border-primary/20",
  planner: "bg-success/10 text-success border-success/20",
  graph: "bg-warning/10 text-warning border-warning/20",
} as const

// ============ Difficulty Colors ============

export const DIFFICULTY_COLORS = {
  beginner: "bg-success/10 text-success border-success/20",
  intermediate: "bg-warning/10 text-warning border-warning/20",
  advanced: "bg-destructive/10 text-destructive border-destructive/20",
} as const

// ============ Template Icons ============
// Using Lucide icon names instead of emojis

export const TEMPLATE_ICONS: Record<string, string> = {
  banking: "Landmark",
  healthcare: "HeartPulse",
  legal: "Scale",
  ecommerce: "ShoppingCart",
  devops: "Settings",
  recruitment: "Users",
  trading: "TrendingUp",
  insurance: "Shield",
  supply_chain: "Package",
  cybersecurity: "Lock",
  real_estate: "Home",
  customer_support: "Headphones",
}

// ============ Phase Icons ============
// Using Lucide icon names

export const PHASE_ICONS: Record<string, string> = {
  observe: "Eye",
  think: "Brain",
  plan: "ClipboardList",
  act: "Zap",
  reflect: "MessageSquare",
}

// ============ Isolation Level Descriptions ============

export const ISOLATION_LEVELS = [
  { id: "L1", label: "L1 - Basic", description: "Shared resources, basic process isolation" },
  { id: "L2", label: "L2 - Standard", description: "Container isolation, limited network" },
  { id: "L3", label: "L3 - Enhanced", description: "VM isolation, encrypted storage" },
  { id: "L4", label: "L4 - Maximum", description: "Hardware isolation, air-gapped network" },
] as const

// ============ Models ============

export const LLM_MODELS = [
  { id: "mistral-large-latest", label: "Mistral Large", provider: "Mistral" },
  { id: "mistral-medium-latest", label: "Mistral Medium", provider: "Mistral" },
  { id: "gpt-4-turbo", label: "GPT-4 Turbo", provider: "OpenAI" },
  { id: "gpt-4", label: "GPT-4", provider: "OpenAI" },
  { id: "claude-3-opus", label: "Claude 3 Opus", provider: "Anthropic" },
  { id: "claude-3-sonnet", label: "Claude 3 Sonnet", provider: "Anthropic" },
] as const

// ============ Time Ranges ============

export const TIME_RANGES = ["1h", "24h", "7d", "30d"] as const

// ============ Keyboard Shortcuts ============

export const KEYBOARD_SHORTCUTS = {
  search: { key: "k", meta: true, description: "Open search" },
  newSandbox: { key: "n", meta: true, shift: true, description: "New sandbox" },
  newAgent: { key: "a", meta: true, shift: true, description: "New agent" },
  settings: { key: ",", meta: true, description: "Settings" },
} as const

// ============ Navigation Items ============

export const NAV_ITEMS = [
  { href: "/", label: "Dashboard", icon: "LayoutDashboard" },
  { href: "/sandboxes", label: "Sandboxes", icon: "Box" },
  { href: "/agents", label: "Agents", icon: "Zap" },
  { href: "/runs", label: "Runs", icon: "Play" },
  { href: "/templates", label: "Templates", icon: "Layout" },
  { href: "/observability", label: "Observability", icon: "Eye" },
  { href: "/settings", label: "Settings", icon: "Settings" },
] as const

// ============ API Endpoints ============

export const API_ENDPOINTS = {
  sandboxes: "/api/v1/sandboxes",
  agents: "/api/v1/agents",
  runs: "/api/v1/runs",
  templates: "/api/v1/templates",
  auth: "/api/v1/auth",
  metrics: "/api/v1/metrics",
  health: "/api/v1/health",
} as const
