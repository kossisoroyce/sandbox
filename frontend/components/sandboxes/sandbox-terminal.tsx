"use client"

import { useState, useRef, useEffect, useCallback } from "react"
import { X, Terminal, Send, Loader2, Copy, Check } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { cn } from "@/lib/utils"

interface SandboxTerminalProps {
  endpoint: string
  apiKey: string
  sandboxId: string
  sandboxType: string
  isOpen: boolean
  onClose: () => void
}

interface CommandOutput {
  command: string
  output: string
  error: string | null
  success: boolean
  timestamp: Date
  executionTime: number
}

export function SandboxTerminal({
  endpoint,
  apiKey,
  sandboxId,
  sandboxType,
  isOpen,
  onClose,
}: SandboxTerminalProps) {
  const [command, setCommand] = useState("")
  const [history, setHistory] = useState<CommandOutput[]>([])
  const [isExecuting, setIsExecuting] = useState(false)
  const [commandHistory, setCommandHistory] = useState<string[]>([])
  const [historyIndex, setHistoryIndex] = useState(-1)
  const [copied, setCopied] = useState(false)
  const outputRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLInputElement>(null)

  const scrollToBottom = useCallback(() => {
    if (outputRef.current) {
      outputRef.current.scrollTop = outputRef.current.scrollHeight
    }
  }, [])

  useEffect(() => {
    scrollToBottom()
  }, [history, scrollToBottom])

  useEffect(() => {
    if (isOpen && inputRef.current) {
      inputRef.current.focus()
    }
  }, [isOpen])

  const executeCommand = async (cmd: string) => {
    if (!cmd.trim()) return

    setIsExecuting(true)
    setCommandHistory((prev) => [...prev, cmd])
    setHistoryIndex(-1)

    const startTime = Date.now()

    try {
      const response = await fetch(`${endpoint}/shell`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-API-Key": apiKey,
        },
        body: JSON.stringify({ command: cmd, timeout: 30 }),
      })

      const data = await response.json()
      const executionTime = Date.now() - startTime

      setHistory((prev) => [
        ...prev,
        {
          command: cmd,
          output: data.output || "",
          error: data.error || null,
          success: data.success,
          timestamp: new Date(),
          executionTime,
        },
      ])
    } catch (error) {
      setHistory((prev) => [
        ...prev,
        {
          command: cmd,
          output: "",
          error: error instanceof Error ? error.message : "Connection failed",
          success: false,
          timestamp: new Date(),
          executionTime: Date.now() - startTime,
        },
      ])
    } finally {
      setIsExecuting(false)
      setCommand("")
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter" && !isExecuting) {
      executeCommand(command)
    } else if (e.key === "ArrowUp") {
      e.preventDefault()
      if (commandHistory.length > 0) {
        const newIndex = historyIndex < commandHistory.length - 1 ? historyIndex + 1 : historyIndex
        setHistoryIndex(newIndex)
        setCommand(commandHistory[commandHistory.length - 1 - newIndex] || "")
      }
    } else if (e.key === "ArrowDown") {
      e.preventDefault()
      if (historyIndex > 0) {
        const newIndex = historyIndex - 1
        setHistoryIndex(newIndex)
        setCommand(commandHistory[commandHistory.length - 1 - newIndex] || "")
      } else {
        setHistoryIndex(-1)
        setCommand("")
      }
    } else if (e.key === "c" && e.ctrlKey) {
      if (isExecuting) {
        setIsExecuting(false)
      }
    }
  }

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  if (!isOpen) return null

  return (
    <div className="fixed inset-0 z-50 bg-black/80 flex items-center justify-center p-4">
      <div className="bg-zinc-900 border border-zinc-700 rounded-lg w-full max-w-4xl h-[600px] flex flex-col shadow-2xl">
        {/* Header */}
        <div className="flex items-center justify-between px-4 py-3 border-b border-zinc-700 bg-zinc-800/50 rounded-t-lg">
          <div className="flex items-center gap-3">
            <Terminal className="w-5 h-5 text-green-500" />
            <div>
              <h3 className="font-semibold text-white text-sm">Sandbox Terminal</h3>
              <p className="text-xs text-zinc-400">
                {sandboxType} • {sandboxId.slice(0, 8)}...
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <span className="flex items-center gap-1.5 text-xs text-zinc-400">
              <span className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
              Connected
            </span>
            <Button
              variant="ghost"
              size="icon"
              onClick={onClose}
              className="h-8 w-8 text-zinc-400 hover:text-white"
            >
              <X className="w-4 h-4" />
            </Button>
          </div>
        </div>

        {/* Output Area */}
        <div
          ref={outputRef}
          className="flex-1 overflow-y-auto p-4 font-mono text-sm bg-zinc-950"
        >
          {/* Welcome Message */}
          <div className="text-zinc-500 mb-4">
            <div className="text-green-400">╔══════════════════════════════════════════════════╗</div>
            <div className="text-green-400">║  Sandbox Terminal - {sandboxType.toUpperCase().padEnd(28)}║</div>
            <div className="text-green-400">╚══════════════════════════════════════════════════╝</div>
            <div className="mt-2">Connected to: {endpoint}</div>
            <div>Type commands to execute in the sandbox environment.</div>
            <div className="text-zinc-600 mt-1">───────────────────────────────────────────────────</div>
          </div>

          {/* Command History */}
          {history.map((item, index) => (
            <div key={index} className="mb-4">
              {/* Command */}
              <div className="flex items-center gap-2 text-zinc-300">
                <span className="text-green-500">$</span>
                <span>{item.command}</span>
                <span className="text-zinc-600 text-xs ml-auto">
                  {item.executionTime}ms
                </span>
              </div>

              {/* Output */}
              {item.output && (
                <div className="mt-1 pl-4 text-zinc-400 whitespace-pre-wrap relative group">
                  {item.output}
                  <button
                    onClick={() => copyToClipboard(item.output)}
                    className="absolute right-0 top-0 opacity-0 group-hover:opacity-100 transition-opacity"
                  >
                    {copied ? (
                      <Check className="w-4 h-4 text-green-500" />
                    ) : (
                      <Copy className="w-4 h-4 text-zinc-500 hover:text-zinc-300" />
                    )}
                  </button>
                </div>
              )}

              {/* Error */}
              {item.error && (
                <div className="mt-1 pl-4 text-red-400 whitespace-pre-wrap">
                  {item.error}
                </div>
              )}
            </div>
          ))}

          {/* Executing Indicator */}
          {isExecuting && (
            <div className="flex items-center gap-2 text-zinc-400">
              <Loader2 className="w-4 h-4 animate-spin" />
              <span>Executing...</span>
            </div>
          )}
        </div>

        {/* Input Area */}
        <div className="border-t border-zinc-700 p-3 bg-zinc-900/50">
          <div className="flex items-center gap-2">
            <span className="text-green-500 font-mono">$</span>
            <Input
              ref={inputRef}
              value={command}
              onChange={(e) => setCommand(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Enter command..."
              disabled={isExecuting}
              className={cn(
                "flex-1 bg-transparent border-none text-white font-mono placeholder:text-zinc-600",
                "focus-visible:ring-0 focus-visible:ring-offset-0"
              )}
            />
            <Button
              size="icon"
              onClick={() => executeCommand(command)}
              disabled={isExecuting || !command.trim()}
              className="h-8 w-8 bg-green-600 hover:bg-green-700"
            >
              {isExecuting ? (
                <Loader2 className="w-4 h-4 animate-spin" />
              ) : (
                <Send className="w-4 h-4" />
              )}
            </Button>
          </div>
          <div className="flex items-center gap-4 mt-2 text-xs text-zinc-500">
            <span>↑↓ History</span>
            <span>Enter Execute</span>
            <span>Ctrl+C Cancel</span>
          </div>
        </div>
      </div>
    </div>
  )
}
