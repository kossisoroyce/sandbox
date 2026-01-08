/**
 * WebSocket Client
 * 
 * Real-time connection for live updates from the SBaaS platform.
 * Handles reconnection, heartbeat, and typed event subscriptions.
 */

type WebSocketEventType =
  | "sandbox:created"
  | "sandbox:updated"
  | "sandbox:deleted"
  | "sandbox:status"
  | "agent:deployed"
  | "agent:updated"
  | "run:started"
  | "run:step"
  | "run:completed"
  | "run:failed"
  | "notification"
  | "metrics:update"

interface WebSocketEvent<T = unknown> {
  type: WebSocketEventType
  payload: T
  timestamp: string
}

type EventHandler<T = unknown> = (event: WebSocketEvent<T>) => void

interface WebSocketConfig {
  url: string
  reconnectInterval?: number
  maxReconnectAttempts?: number
  heartbeatInterval?: number
  onOpen?: () => void
  onClose?: () => void
  onError?: (error: Event) => void
}

class SBaaSWebSocket {
  private ws: WebSocket | null = null
  private config: Required<WebSocketConfig>
  private handlers: Map<WebSocketEventType, Set<EventHandler>> = new Map()
  private globalHandlers: Set<EventHandler> = new Set()
  private reconnectAttempts = 0
  private reconnectTimeout: NodeJS.Timeout | null = null
  private heartbeatInterval: NodeJS.Timeout | null = null
  private isIntentionallyClosed = false

  constructor(config: WebSocketConfig) {
    this.config = {
      reconnectInterval: 3000,
      maxReconnectAttempts: 10,
      heartbeatInterval: 30000,
      onOpen: () => {},
      onClose: () => {},
      onError: () => {},
      ...config,
    }
  }

  connect(): void {
    if (this.ws?.readyState === WebSocket.OPEN) return

    this.isIntentionallyClosed = false

    try {
      this.ws = new WebSocket(this.config.url)

      this.ws.onopen = () => {
        console.log("[WebSocket] Connected")
        this.reconnectAttempts = 0
        this.startHeartbeat()
        this.config.onOpen()
      }

      this.ws.onclose = (event) => {
        console.log("[WebSocket] Disconnected", event.code)
        this.stopHeartbeat()
        this.config.onClose()

        if (!this.isIntentionallyClosed) {
          this.attemptReconnect()
        }
      }

      this.ws.onerror = (error) => {
        console.error("[WebSocket] Error", error)
        this.config.onError(error)
      }

      this.ws.onmessage = (message) => {
        try {
          const event: WebSocketEvent = JSON.parse(message.data)
          this.handleEvent(event)
        } catch (err) {
          console.error("[WebSocket] Failed to parse message", err)
        }
      }
    } catch (err) {
      console.error("[WebSocket] Failed to connect", err)
      this.attemptReconnect()
    }
  }

  disconnect(): void {
    this.isIntentionallyClosed = true
    this.stopHeartbeat()
    if (this.reconnectTimeout) {
      clearTimeout(this.reconnectTimeout)
    }
    if (this.ws) {
      this.ws.close()
      this.ws = null
    }
  }

  private attemptReconnect(): void {
    if (this.reconnectAttempts >= this.config.maxReconnectAttempts) {
      console.error("[WebSocket] Max reconnect attempts reached")
      return
    }

    this.reconnectAttempts++
    console.log(`[WebSocket] Reconnecting... attempt ${this.reconnectAttempts}`)

    this.reconnectTimeout = setTimeout(() => {
      this.connect()
    }, this.config.reconnectInterval)
  }

  private startHeartbeat(): void {
    this.heartbeatInterval = setInterval(() => {
      if (this.ws?.readyState === WebSocket.OPEN) {
        this.ws.send(JSON.stringify({ type: "ping" }))
      }
    }, this.config.heartbeatInterval)
  }

  private stopHeartbeat(): void {
    if (this.heartbeatInterval) {
      clearInterval(this.heartbeatInterval)
      this.heartbeatInterval = null
    }
  }

  private handleEvent(event: WebSocketEvent): void {
    // Call type-specific handlers
    const typeHandlers = this.handlers.get(event.type)
    if (typeHandlers) {
      typeHandlers.forEach((handler) => handler(event))
    }

    // Call global handlers
    this.globalHandlers.forEach((handler) => handler(event))
  }

  on<T = unknown>(type: WebSocketEventType, handler: EventHandler<T>): () => void {
    if (!this.handlers.has(type)) {
      this.handlers.set(type, new Set())
    }
    this.handlers.get(type)!.add(handler as EventHandler)

    // Return unsubscribe function
    return () => {
      this.handlers.get(type)?.delete(handler as EventHandler)
    }
  }

  onAny(handler: EventHandler): () => void {
    this.globalHandlers.add(handler)
    return () => {
      this.globalHandlers.delete(handler)
    }
  }

  off(type: WebSocketEventType, handler?: EventHandler): void {
    if (handler) {
      this.handlers.get(type)?.delete(handler)
    } else {
      this.handlers.delete(type)
    }
  }

  send<T = unknown>(type: string, payload: T): void {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({ type, payload, timestamp: new Date().toISOString() }))
    } else {
      console.warn("[WebSocket] Cannot send message, not connected")
    }
  }

  get isConnected(): boolean {
    return this.ws?.readyState === WebSocket.OPEN
  }
}

// ============ Singleton Instance ============

let wsInstance: SBaaSWebSocket | null = null

export function getWebSocket(): SBaaSWebSocket {
  if (!wsInstance) {
    const wsUrl = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000/ws"
    wsInstance = new SBaaSWebSocket({
      url: wsUrl,
      onOpen: () => console.log("SBaaS WebSocket connected"),
      onClose: () => console.log("SBaaS WebSocket disconnected"),
    })
  }
  return wsInstance
}

export function connectWebSocket(): void {
  getWebSocket().connect()
}

export function disconnectWebSocket(): void {
  getWebSocket().disconnect()
}

// ============ React Hook ============

import { useEffect, useState, useCallback } from "react"

export function useWebSocket() {
  const [isConnected, setIsConnected] = useState(false)
  const ws = getWebSocket()

  useEffect(() => {
    const checkConnection = () => {
      setIsConnected(ws.isConnected)
    }

    // Check immediately
    checkConnection()

    // Set up interval to check connection status
    const interval = setInterval(checkConnection, 1000)

    return () => clearInterval(interval)
  }, [ws])

  const subscribe = useCallback(
    <T = unknown>(type: WebSocketEventType, handler: EventHandler<T>) => {
      return ws.on(type, handler)
    },
    [ws]
  )

  const subscribeAll = useCallback(
    (handler: EventHandler) => {
      return ws.onAny(handler)
    },
    [ws]
  )

  const send = useCallback(
    <T = unknown>(type: string, payload: T) => {
      ws.send(type, payload)
    },
    [ws]
  )

  return {
    isConnected,
    subscribe,
    subscribeAll,
    send,
    connect: () => ws.connect(),
    disconnect: () => ws.disconnect(),
  }
}

// ============ Event-specific Hooks ============

export function useRunUpdates(runId: string, onUpdate: (step: unknown) => void) {
  const { subscribe } = useWebSocket()

  useEffect(() => {
    const unsubscribe = subscribe("run:step", (event) => {
      if ((event.payload as { runId?: string })?.runId === runId) {
        onUpdate(event.payload)
      }
    })

    return unsubscribe
  }, [runId, onUpdate, subscribe])
}

export function useSandboxStatus(sandboxId: string, onStatusChange: (status: string) => void) {
  const { subscribe } = useWebSocket()

  useEffect(() => {
    const unsubscribe = subscribe("sandbox:status", (event) => {
      if ((event.payload as { sandboxId?: string })?.sandboxId === sandboxId) {
        onStatusChange((event.payload as { status: string }).status)
      }
    })

    return unsubscribe
  }, [sandboxId, onStatusChange, subscribe])
}

export function useNotifications(onNotification: (notification: unknown) => void) {
  const { subscribe } = useWebSocket()

  useEffect(() => {
    const unsubscribe = subscribe("notification", (event) => {
      onNotification(event.payload)
    })

    return unsubscribe
  }, [onNotification, subscribe])
}

export type { WebSocketEvent, WebSocketEventType, EventHandler }
export { SBaaSWebSocket }
