"use client"

import Link from "next/link"
import { usePathname, useRouter } from "next/navigation"
import {
  LayoutDashboard,
  Box,
  Zap,
  Play,
  Layout,
  Eye,
  Settings,
  ChevronLeft,
  ChevronRight,
  LogOut,
  User,
  Moon,
  Sun,
  MoreHorizontal,
} from "lucide-react"
import { cn } from "@/lib/utils"
import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import { useAuth } from "@/hooks/use-auth"
import { useState } from "react"

interface SidebarProps {
  open: boolean
  onOpenChange: (open: boolean) => void
}

export function Sidebar({ open, onOpenChange }: SidebarProps) {
  const pathname = usePathname()
  const router = useRouter()
  const { user, signOut } = useAuth()
  const [theme, setTheme] = useState<"dark" | "light">("dark")

  const navItems = [
    { href: "/", label: "Dashboard", icon: LayoutDashboard },
    { href: "/sandboxes", label: "Sandboxes", icon: Box },
    { href: "/agents", label: "Agents", icon: Zap },
    { href: "/runs", label: "Runs", icon: Play },
    { href: "/templates", label: "Templates", icon: Layout },
    { href: "/observability", label: "Observability", icon: Eye },
    { href: "/settings", label: "Settings", icon: Settings },
  ]

  const isActive = (href: string) => pathname === href

  return (
    <aside
      className={cn(
        "flex flex-col bg-sidebar border-r border-sidebar-border transition-all duration-300 ease-out",
        open ? "w-56" : "w-14",
      )}
    >
      {/* Logo */}
      <div className="flex items-center justify-between px-3 py-2.5 border-b border-sidebar-border">
        <div className={cn("flex items-center gap-2 transition-opacity duration-300", !open && "opacity-0 w-0")}>
          <div className="w-7 h-7 bg-gradient-to-br from-primary to-secondary rounded-md flex items-center justify-center">
            <Zap className="w-4 h-4 text-primary-foreground" />
          </div>
          <span className="font-semibold text-foreground whitespace-nowrap">SBaaS</span>
        </div>
        <Button variant="ghost" size="icon" onClick={() => onOpenChange(!open)} className="ml-auto">
          {open ? <ChevronLeft className="w-4 h-4" /> : <ChevronRight className="w-4 h-4" />}
        </Button>
      </div>

      {/* Navigation */}
      <nav className="flex-1 overflow-y-auto p-1.5 space-y-0.5">
        {navItems.map((item) => {
          const Icon = item.icon
          const active = isActive(item.href)

          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex items-center gap-2.5 px-2.5 py-1.5 rounded-md transition-colors duration-200 group text-sm",
                active
                  ? "bg-sidebar-primary text-sidebar-primary-foreground"
                  : "text-sidebar-foreground hover:bg-sidebar-accent hover:text-sidebar-accent-foreground",
              )}
              title={!open ? item.label : undefined}
            >
              <Icon className="w-4 h-4 flex-shrink-0" />
              <span className={cn("whitespace-nowrap transition-opacity duration-300", !open && "opacity-0 w-0")}>
                {item.label}
              </span>
            </Link>
          )
        })}
      </nav>

      {/* User Menu */}
      <div className="p-2 border-t border-sidebar-border">
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button
              variant="ghost"
              size={open ? "default" : "icon"}
              className={cn("w-full justify-between gap-2", open ? "" : "px-0 justify-center")}
              title="User menu"
            >
              <div className="flex items-center gap-2">
                <div className="w-6 h-6 rounded-full bg-muted flex items-center justify-center">
                  <User className="w-3 h-3" />
                </div>
                <span className={cn("text-sm truncate max-w-[120px] transition-opacity duration-300", !open && "opacity-0 w-0")}>
                  {user?.email || "Account"}
                </span>
              </div>
              <MoreHorizontal className={cn("w-4 h-4 transition-opacity duration-300", !open && "opacity-0 w-0")} />
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" side="top" className="w-48">
            <DropdownMenuItem onClick={() => router.push("/settings")}>
              <User className="w-4 h-4 mr-2" />
              Profile
            </DropdownMenuItem>
            <DropdownMenuItem
              onClick={() => {
                const newTheme = theme === "dark" ? "light" : "dark"
                setTheme(newTheme)
                document.documentElement.classList.toggle("dark", newTheme === "dark")
              }}
            >
              {theme === "dark" ? <Sun className="w-4 h-4 mr-2" /> : <Moon className="w-4 h-4 mr-2" />}
              {theme === "dark" ? "Light Mode" : "Dark Mode"}
            </DropdownMenuItem>
            <DropdownMenuSeparator />
            <DropdownMenuItem
              onClick={async () => {
                await signOut()
                router.push("/login")
              }}
              className="text-muted-foreground"
            >
              <LogOut className="w-4 h-4 mr-2" />
              Sign Out
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
    </aside>
  )
}
