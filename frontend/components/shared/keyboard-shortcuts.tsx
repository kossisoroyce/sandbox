"use client"

import { useState, useEffect } from "react"
import { motion, AnimatePresence } from "framer-motion"
import { Keyboard, X } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog"

interface ShortcutCategory {
  name: string
  shortcuts: {
    keys: string[]
    description: string
  }[]
}

const shortcutCategories: ShortcutCategory[] = [
  {
    name: "General",
    shortcuts: [
      { keys: ["⌘", "K"], description: "Open command palette" },
      { keys: ["⌘", ","], description: "Open settings" },
      { keys: ["?"], description: "Show keyboard shortcuts" },
      { keys: ["Esc"], description: "Close dialogs / Cancel" },
    ],
  },
  {
    name: "Navigation",
    shortcuts: [
      { keys: ["G", "D"], description: "Go to Dashboard" },
      { keys: ["G", "S"], description: "Go to Sandboxes" },
      { keys: ["G", "A"], description: "Go to Agents" },
      { keys: ["G", "R"], description: "Go to Runs" },
      { keys: ["G", "T"], description: "Go to Templates" },
      { keys: ["G", "O"], description: "Go to Observability" },
    ],
  },
  {
    name: "Actions",
    shortcuts: [
      { keys: ["⌘", "⇧", "N"], description: "Create new sandbox" },
      { keys: ["⌘", "⇧", "A"], description: "Create new agent" },
      { keys: ["⌘", "⇧", "R"], description: "Start new run" },
      { keys: ["⌘", "Enter"], description: "Submit / Confirm" },
    ],
  },
  {
    name: "View",
    shortcuts: [
      { keys: ["⌘", "["], description: "Collapse sidebar" },
      { keys: ["⌘", "]"], description: "Expand sidebar" },
      { keys: ["⌘", "\\"], description: "Toggle sidebar" },
      { keys: ["⌘", "⇧", "L"], description: "Toggle dark/light mode" },
    ],
  },
  {
    name: "Tables & Lists",
    shortcuts: [
      { keys: ["↑", "↓"], description: "Navigate rows" },
      { keys: ["Enter"], description: "Open selected item" },
      { keys: ["⌘", "A"], description: "Select all" },
      { keys: ["Delete"], description: "Delete selected" },
    ],
  },
]

interface KeyboardShortcutsProps {
  open: boolean
  onOpenChange: (open: boolean) => void
}

export function KeyboardShortcuts({ open, onOpenChange }: KeyboardShortcutsProps) {
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-2xl max-h-[80vh] overflow-hidden flex flex-col">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            <Keyboard className="w-5 h-5" />
            Keyboard Shortcuts
          </DialogTitle>
        </DialogHeader>

        <div className="overflow-y-auto flex-1 pr-2 -mr-2">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 py-4">
            {shortcutCategories.map((category) => (
              <div key={category.name}>
                <h4 className="text-sm font-semibold text-foreground mb-3">{category.name}</h4>
                <div className="space-y-2">
                  {category.shortcuts.map((shortcut, index) => (
                    <motion.div
                      key={index}
                      initial={{ opacity: 0, x: -10 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: index * 0.02 }}
                      className="flex items-center justify-between py-1.5"
                    >
                      <span className="text-sm text-muted-foreground">{shortcut.description}</span>
                      <div className="flex items-center gap-1">
                        {shortcut.keys.map((key, i) => (
                          <span key={i}>
                            <kbd className="px-2 py-1 text-xs font-mono bg-muted border border-border rounded shadow-sm">
                              {key}
                            </kbd>
                            {i < shortcut.keys.length - 1 && (
                              <span className="text-muted-foreground mx-0.5">+</span>
                            )}
                          </span>
                        ))}
                      </div>
                    </motion.div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="pt-4 border-t border-border">
          <p className="text-xs text-muted-foreground text-center">
            Press <kbd className="px-1.5 py-0.5 text-xs bg-muted border rounded">?</kbd> anytime to
            show this guide
          </p>
        </div>
      </DialogContent>
    </Dialog>
  )
}

// ============ Hook for Keyboard Shortcuts ============

export function useKeyboardShortcuts() {
  const [showShortcuts, setShowShortcuts] = useState(false)

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      // Show shortcuts with ?
      if (e.key === "?" && !e.metaKey && !e.ctrlKey) {
        // Don't trigger if typing in an input
        if (
          document.activeElement?.tagName === "INPUT" ||
          document.activeElement?.tagName === "TEXTAREA"
        ) {
          return
        }
        e.preventDefault()
        setShowShortcuts(true)
      }
    }

    document.addEventListener("keydown", handleKeyDown)
    return () => document.removeEventListener("keydown", handleKeyDown)
  }, [])

  return {
    showShortcuts,
    setShowShortcuts,
  }
}

// ============ Global Keyboard Handler ============

interface KeyboardHandlerProps {
  children: React.ReactNode
}

export function KeyboardHandler({ children }: KeyboardHandlerProps) {
  const { showShortcuts, setShowShortcuts } = useKeyboardShortcuts()

  useEffect(() => {
    let gPressed = false
    let gTimeout: NodeJS.Timeout | null = null

    const handleKeyDown = (e: KeyboardEvent) => {
      // Skip if in input
      if (
        document.activeElement?.tagName === "INPUT" ||
        document.activeElement?.tagName === "TEXTAREA"
      ) {
        return
      }

      // G + key navigation
      if (e.key === "g" && !e.metaKey && !e.ctrlKey) {
        gPressed = true
        gTimeout = setTimeout(() => {
          gPressed = false
        }, 1000)
        return
      }

      if (gPressed) {
        gPressed = false
        if (gTimeout) clearTimeout(gTimeout)

        const routes: Record<string, string> = {
          d: "/",
          s: "/sandboxes",
          a: "/agents",
          r: "/runs",
          t: "/templates",
          o: "/observability",
        }

        if (routes[e.key]) {
          e.preventDefault()
          window.location.href = routes[e.key]
        }
      }

      // Cmd+Shift shortcuts
      if ((e.metaKey || e.ctrlKey) && e.shiftKey) {
        switch (e.key.toLowerCase()) {
          case "n":
            e.preventDefault()
            window.location.href = "/sandboxes?create=true"
            break
          case "a":
            e.preventDefault()
            window.location.href = "/agents?create=true"
            break
          case "r":
            e.preventDefault()
            window.location.href = "/runs?create=true"
            break
          case "l":
            e.preventDefault()
            document.documentElement.classList.toggle("dark")
            break
        }
      }

      // Cmd+, for settings
      if ((e.metaKey || e.ctrlKey) && e.key === ",") {
        e.preventDefault()
        window.location.href = "/settings"
      }
    }

    document.addEventListener("keydown", handleKeyDown)
    return () => document.removeEventListener("keydown", handleKeyDown)
  }, [])

  return (
    <>
      {children}
      <KeyboardShortcuts open={showShortcuts} onOpenChange={setShowShortcuts} />
    </>
  )
}

// ============ Shortcut Hint Component ============

interface ShortcutHintProps {
  keys: string[]
  className?: string
}

export function ShortcutHint({ keys, className }: ShortcutHintProps) {
  return (
    <span className={`inline-flex items-center gap-0.5 ${className}`}>
      {keys.map((key, i) => (
        <span key={i}>
          <kbd className="px-1.5 py-0.5 text-[10px] font-mono bg-muted border border-border rounded">
            {key}
          </kbd>
          {i < keys.length - 1 && <span className="text-muted-foreground mx-0.5">+</span>}
        </span>
      ))}
    </span>
  )
}
