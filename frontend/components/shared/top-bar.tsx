"use client"

import { useState } from "react"
import { useRouter } from "next/navigation"
import { Menu, Search, Bell, Sun, Moon } from "lucide-react"
import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import { CommandPalette, useCommandPalette } from "./command-palette"

interface TopBarProps {
  onMenuClick: () => void
}

const notifications = [
  { id: 1, title: "Sandbox started", message: "Production Banking Env is now running", time: "2m ago", unread: true },
  { id: 2, title: "Run completed", message: "Fraud detection run finished successfully", time: "5m ago", unread: true },
  { id: 3, title: "Agent deployed", message: "Healthcare Diagnostics v2.1 deployed", time: "1h ago", unread: false },
]

export function TopBar({ onMenuClick }: TopBarProps) {
  const router = useRouter()
  const { open: cmdOpen, setOpen: setCmdOpen } = useCommandPalette()
  const [theme, setTheme] = useState<"dark" | "light">("dark")
  
  const unreadCount = notifications.filter((n) => n.unread).length

  const toggleTheme = () => {
    const newTheme = theme === "dark" ? "light" : "dark"
    setTheme(newTheme)
    document.documentElement.classList.toggle("dark", newTheme === "dark")
  }

  return (
    <>
      <header className="bg-card border-b border-border px-4 py-2 flex items-center justify-between gap-3">
        <div className="flex items-center gap-4 flex-1">
          <Button variant="ghost" size="icon" onClick={onMenuClick} className="md:hidden">
            <Menu className="w-4 h-4" />
          </Button>

          {/* Search - Opens Command Palette */}
          <button
            onClick={() => setCmdOpen(true)}
            className="hidden md:flex items-center gap-2 flex-1 max-w-md px-3 py-2 text-sm text-muted-foreground bg-background border border-border rounded-lg hover:border-primary/50 transition-colors"
          >
            <Search className="w-4 h-4" />
            <span>Search or type a command...</span>
            <kbd className="ml-auto pointer-events-none inline-flex h-5 select-none items-center gap-1 rounded border bg-muted px-1.5 font-mono text-[10px] font-medium text-muted-foreground">
              ⌘K
            </kbd>
          </button>
        </div>

        {/* Right actions */}
        <div className="flex items-center gap-1">
          {/* Theme Toggle */}
          <Button variant="ghost" size="icon" onClick={toggleTheme} title="Toggle theme">
            {theme === "dark" ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
          </Button>

          {/* Notifications */}
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button variant="ghost" size="icon" className="relative" title="Notifications">
                <Bell className="w-4 h-4" />
                {unreadCount > 0 && (
                  <span className="absolute -top-0.5 -right-0.5 w-4 h-4 bg-destructive text-destructive-foreground text-[10px] font-bold rounded-full flex items-center justify-center">
                    {unreadCount}
                  </span>
                )}
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end" className="w-80">
              <DropdownMenuLabel className="flex items-center justify-between">
                Notifications
                {unreadCount > 0 && (
                  <span className="text-xs text-muted-foreground font-normal">
                    {unreadCount} unread
                  </span>
                )}
              </DropdownMenuLabel>
              <DropdownMenuSeparator />
              {notifications.map((notification) => (
                <DropdownMenuItem key={notification.id} className="flex-col items-start gap-1 p-3">
                  <div className="flex items-start gap-2 w-full">
                    {notification.unread && (
                      <span className="w-2 h-2 bg-primary rounded-full mt-1.5 flex-shrink-0" />
                    )}
                    <div className={notification.unread ? "" : "pl-4"}>
                      <p className="text-sm font-medium">{notification.title}</p>
                      <p className="text-xs text-muted-foreground">{notification.message}</p>
                      <p className="text-xs text-muted-foreground mt-1">{notification.time}</p>
                    </div>
                  </div>
                </DropdownMenuItem>
              ))}
              <DropdownMenuSeparator />
              <DropdownMenuItem
                className="justify-center text-primary"
                onClick={() => router.push("/settings?tab=notifications")}
              >
                View all notifications
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        </div>
      </header>

      {/* Command Palette */}
      <CommandPalette open={cmdOpen} onOpenChange={setCmdOpen} />
    </>
  )
}
