"use client"

import { useEffect, useState, useCallback } from "react"
import { useRouter } from "next/navigation"
import {
  LayoutDashboard,
  Box,
  Zap,
  Play,
  Layout,
  Eye,
  Settings,
  Plus,
  Search,
  FileText,
} from "lucide-react"
import {
  CommandDialog,
  CommandEmpty,
  CommandGroup,
  CommandInput,
  CommandItem,
  CommandList,
  CommandSeparator,
} from "@/components/ui/command"

interface CommandPaletteProps {
  open: boolean
  onOpenChange: (open: boolean) => void
}

const navigationItems = [
  { icon: LayoutDashboard, label: "Dashboard", href: "/", shortcut: "G D" },
  { icon: Box, label: "Sandboxes", href: "/sandboxes", shortcut: "G S" },
  { icon: Zap, label: "Agents", href: "/agents", shortcut: "G A" },
  { icon: Play, label: "Runs", href: "/runs", shortcut: "G R" },
  { icon: Layout, label: "Templates", href: "/templates", shortcut: "G T" },
  { icon: Eye, label: "Observability", href: "/observability", shortcut: "G O" },
  { icon: Settings, label: "Settings", href: "/settings", shortcut: "G ," },
]

const quickActions = [
  { icon: Plus, label: "Create Sandbox", action: "create-sandbox", shortcut: "⇧⌘N" },
  { icon: Plus, label: "Create Agent", action: "create-agent", shortcut: "⇧⌘A" },
  { icon: Play, label: "Start Run", action: "start-run", shortcut: "⇧⌘R" },
]

const recentItems = [
  { icon: Box, label: "Production Banking Env", type: "sandbox", href: "/sandboxes/1" },
  { icon: Zap, label: "Banking Fraud Detector", type: "agent", href: "/agents/1" },
  { icon: FileText, label: "run-001", type: "run", href: "/runs/run-001" },
]

export function CommandPalette({ open, onOpenChange }: CommandPaletteProps) {
  const router = useRouter()
  const [search, setSearch] = useState("")

  const handleSelect = useCallback(
    (value: string) => {
      onOpenChange(false)
      
      if (value.startsWith("/")) {
        router.push(value)
      } else if (value.startsWith("action:")) {
        const action = value.replace("action:", "")
        switch (action) {
          case "create-sandbox":
            router.push("/sandboxes?create=true")
            break
          case "create-agent":
            router.push("/agents?create=true")
            break
          case "start-run":
            router.push("/runs?create=true")
            break
        }
      }
    },
    [router, onOpenChange]
  )

  return (
    <CommandDialog open={open} onOpenChange={onOpenChange}>
      <CommandInput
        placeholder="Search or type a command..."
        value={search}
        onValueChange={setSearch}
      />
      <CommandList>
        <CommandEmpty>No results found.</CommandEmpty>

        {!search && (
          <CommandGroup heading="Recent">
            {recentItems.map((item) => (
              <CommandItem
                key={item.href}
                value={item.href}
                onSelect={handleSelect}
                className="gap-2"
              >
                <item.icon className="w-4 h-4 text-muted-foreground" />
                <span>{item.label}</span>
                <span className="ml-auto text-xs text-muted-foreground capitalize">
                  {item.type}
                </span>
              </CommandItem>
            ))}
          </CommandGroup>
        )}

        <CommandSeparator />

        <CommandGroup heading="Quick Actions">
          {quickActions.map((item) => (
            <CommandItem
              key={item.action}
              value={`action:${item.action}`}
              onSelect={handleSelect}
              className="gap-2"
            >
              <item.icon className="w-4 h-4 text-muted-foreground" />
              <span>{item.label}</span>
              <kbd className="ml-auto pointer-events-none inline-flex h-5 select-none items-center gap-1 rounded border bg-muted px-1.5 font-mono text-[10px] font-medium text-muted-foreground">
                {item.shortcut}
              </kbd>
            </CommandItem>
          ))}
        </CommandGroup>

        <CommandSeparator />

        <CommandGroup heading="Navigation">
          {navigationItems.map((item) => (
            <CommandItem
              key={item.href}
              value={item.href}
              onSelect={handleSelect}
              className="gap-2"
            >
              <item.icon className="w-4 h-4 text-muted-foreground" />
              <span>{item.label}</span>
              <kbd className="ml-auto pointer-events-none inline-flex h-5 select-none items-center gap-1 rounded border bg-muted px-1.5 font-mono text-[10px] font-medium text-muted-foreground">
                {item.shortcut}
              </kbd>
            </CommandItem>
          ))}
        </CommandGroup>
      </CommandList>
    </CommandDialog>
  )
}

export function useCommandPalette() {
  const [open, setOpen] = useState(false)

  useEffect(() => {
    const down = (e: KeyboardEvent) => {
      if (e.key === "k" && (e.metaKey || e.ctrlKey)) {
        e.preventDefault()
        setOpen((open) => !open)
      }
    }

    document.addEventListener("keydown", down)
    return () => document.removeEventListener("keydown", down)
  }, [])

  return { open, setOpen }
}
