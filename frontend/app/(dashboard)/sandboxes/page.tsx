"use client"

import { useState } from "react"
import {
  Grid3x3,
  List,
  Plus,
  Play,
  Square,
  Trash2,
  MoreVertical,
  Shield,
  Box,
  Landmark,
  HeartPulse,
  Scale,
  ShoppingCart,
  Terminal,
  Package,
  ExternalLink,
  type LucideIcon,
} from "lucide-react"
import { Card } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog"
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from "@/components/ui/dropdown-menu"
import { Badge } from "@/components/ui/badge"
import { CreateSandboxWizard } from "@/components/sandboxes/create-sandbox-wizard"
import { useSandboxes } from "@/hooks/use-sandboxes"
import { SandboxTerminal } from "@/components/sandboxes/sandbox-terminal"
import { SandboxResourcesModal } from "@/components/sandboxes/sandbox-resources-modal"

const templateIcons: Record<string, LucideIcon> = {
  banking: Landmark,
  healthcare: HeartPulse,
  legal: Scale,
  ecommerce: ShoppingCart,
  default: Box,
}

export default function SandboxesPage() {
  const [view, setView] = useState<"grid" | "list">("grid")
  const [openDialog, setOpenDialog] = useState(false)
  const [terminalSandbox, setTerminalSandbox] = useState<{ id: string; endpoint: string; apiKey: string; type: string } | null>(null)
  const [resourcesSandbox, setResourcesSandbox] = useState<{ id: string; endpoint: string; apiKey: string; type: string } | null>(null)
  const { sandboxes, loading, startSandbox, stopSandbox, deleteSandbox } = useSandboxes()

  const handleStart = async (id: string) => {
    try {
      await startSandbox(id)
    } catch (error) {
      console.error("Failed to start sandbox:", error)
    }
  }

  const handleStop = async (id: string) => {
    try {
      await stopSandbox(id)
    } catch (error) {
      console.error("Failed to stop sandbox:", error)
    }
  }

  const handleDelete = async (id: string) => {
    try {
      await deleteSandbox(id)
    } catch (error) {
      console.error("Failed to delete sandbox:", error)
    }
  }

  const formatCPU = (m: number) => {
    return `${(m / 1000).toFixed(1)} vCPU`
  }

  const formatMemory = (mi: number) => {
    return mi >= 1024 ? `${(mi / 1024).toFixed(1)} GB` : `${mi} MB`
  }

  const formatDisk = (gb: number) => {
    return `${gb} GB`
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case "running":
        return "bg-green-500"
      case "creating":
        return "bg-yellow-500 animate-pulse"
      case "stopped":
        return "bg-zinc-400"
      case "failed":
        return "bg-red-500"
      default:
        return "bg-zinc-400"
    }
  }

  const generateEndpoint = (sandbox: { id: string; name: string }) => {
    return `sandbox-${sandbox.id.slice(0, 8)}.local`
  }

  return (
    <div className="p-5 space-y-4">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-xl font-semibold text-foreground">Sandboxes</h1>
          <p className="text-muted-foreground text-sm mt-1">Manage isolated sandbox environments</p>
        </div>
        <Button className="bg-zinc-900 text-zinc-50 hover:bg-zinc-900/90 dark:bg-zinc-50 dark:text-zinc-900 dark:hover:bg-zinc-50/90 gap-2" onClick={() => setOpenDialog(true)}>
          <Plus className="w-4 h-4 mr-1" />
          Create Sandbox
        </Button>
      </div>

      {/* View Toggle */}
      <div className="flex items-center gap-2">
        <Button
          variant={view === "grid" ? "default" : "outline"}
          size="icon"
          onClick={() => setView("grid")}
        >
          <Grid3x3 className="w-4 h-4" />
        </Button>
        <Button
          variant={view === "list" ? "default" : "outline"}
          size="icon"
          onClick={() => setView("list")}
        >
          <List className="w-4 h-4" />
        </Button>
      </div>

      {/* Empty State */}
      {sandboxes.length === 0 && !loading && (
        <Card className="p-8 border border-border bg-card">
          <div className="text-center">
            <Box className="w-10 h-10 mx-auto text-muted-foreground mb-3" />
            <h3 className="text-sm font-medium text-foreground mb-1">No sandboxes</h3>
            <p className="text-xs text-muted-foreground mb-4">Create your first sandbox to get started</p>
            <Button size="sm" className="bg-zinc-900 text-zinc-50 hover:bg-zinc-900/90 dark:bg-zinc-50 dark:text-zinc-900 dark:hover:bg-zinc-50/90" onClick={() => setOpenDialog(true)}>
              <Plus className="w-4 h-4 mr-1" />
              Create Sandbox
            </Button>
          </div>
        </Card>
      )}

      {/* Loading State */}
      {loading && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {[1, 2, 3].map((i) => (
            <Card key={i} className="p-4 border border-border bg-card animate-pulse">
              <div className="h-4 bg-muted rounded w-3/4 mb-2" />
              <div className="h-3 bg-muted rounded w-1/2 mb-4" />
              <div className="h-6 bg-muted rounded w-1/3" />
            </Card>
          ))}
        </div>
      )}

      {/* Grid View */}
      {view === "grid" && sandboxes.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {sandboxes.map((sandbox) => {
            const TemplateIcon = templateIcons[sandbox.template] || templateIcons.default
            return (
              <Card key={sandbox.id} className="border border-border bg-card hover:border-muted-foreground/50 transition-colors">
                <div className="p-4 space-y-3">
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2">
                        <TemplateIcon className="w-4 h-4 text-muted-foreground" />
                        <h3 className="font-medium text-foreground truncate text-sm">{sandbox.name}</h3>
                      </div>
                      <p className="text-xs text-muted-foreground mt-1">{sandbox.template}</p>
                    </div>
                    <DropdownMenu>
                      <DropdownMenuTrigger asChild>
                        <Button variant="ghost" size="icon" className="h-8 w-8">
                          <MoreVertical className="w-4 h-4" />
                        </Button>
                      </DropdownMenuTrigger>
                      <DropdownMenuContent align="end">
                        {sandbox.status === "stopped" && (
                          <DropdownMenuItem onClick={() => handleStart(sandbox.id)}>
                            <Play className="w-4 h-4 mr-2" />
                            Start
                          </DropdownMenuItem>
                        )}
                        {sandbox.status === "running" && (
                          <DropdownMenuItem onClick={() => handleStop(sandbox.id)}>
                            <Square className="w-4 h-4 mr-2" />
                            Stop
                          </DropdownMenuItem>
                        )}
                        <DropdownMenuItem onClick={() => handleDelete(sandbox.id)} className="text-muted-foreground">
                          <Trash2 className="w-4 h-4 mr-2" />
                          Delete
                        </DropdownMenuItem>
                      </DropdownMenuContent>
                    </DropdownMenu>
                  </div>

                  <div className="flex items-center gap-2">
                    <Badge variant="outline" className="text-xs">
                      <div className={`w-2 h-2 rounded-full mr-1.5 ${getStatusColor(sandbox.status)}`} />
                      {sandbox.status}
                    </Badge>
                    <Badge variant="outline" className="text-xs gap-1">
                      <Shield className="w-3 h-3" />
                      {sandbox.isolation_level}
                    </Badge>
                  </div>

                  <div className="pt-2 border-t border-border text-xs text-muted-foreground flex flex-col gap-1">
                    <div>CPU: {formatCPU(sandbox.cpu_limit)}</div>
                    <div>Mem: {formatMemory(sandbox.memory_limit)}</div>
                    <div>Disk: {formatDisk(sandbox.disk_limit)}</div>
                  </div>

                  {/* Connection Parameters */}
                  <div className="pt-2 border-t border-border text-xs space-y-1">
                    <div className="font-medium text-foreground">Connection</div>
                    <div className="flex items-center justify-between">
                      <span className="text-muted-foreground">Endpoint:</span>
                      <code className="bg-muted px-1.5 py-0.5 rounded text-[10px] font-mono truncate max-w-[140px]">
                        {sandbox.endpoint || `sandbox-${sandbox.id.slice(0, 8)}.local`}
                      </code>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-muted-foreground">Port:</span>
                      <code className="bg-muted px-1.5 py-0.5 rounded text-[10px] font-mono">{sandbox.port || 8443}</code>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-muted-foreground">API Key:</span>
                      <code className="bg-muted px-1.5 py-0.5 rounded text-[10px] font-mono">
                        {sandbox.api_key || "••••••••"}
                      </code>
                    </div>
                  </div>

                  {/* Action Buttons */}
                  {sandbox.status === "running" && sandbox.endpoint && (
                    <div className="pt-2 border-t border-border flex gap-2">
                      <Button
                        variant="outline"
                        size="sm"
                        className="flex-1 text-xs h-8"
                        onClick={() => setTerminalSandbox({
                          id: sandbox.id,
                          endpoint: sandbox.endpoint!,
                          apiKey: sandbox.api_key || "",
                          type: sandbox.template
                        })}
                      >
                        <Terminal className="w-3 h-3 mr-1" />
                        Terminal
                      </Button>
                      <Button
                        variant="outline"
                        size="sm"
                        className="flex-1 text-xs h-8"
                        onClick={() => setResourcesSandbox({
                          id: sandbox.id,
                          endpoint: sandbox.endpoint!,
                          apiKey: sandbox.api_key || "",
                          type: sandbox.template
                        })}
                      >
                        <Package className="w-3 h-3 mr-1" />
                        Resources
                      </Button>
                      <Button
                        variant="outline"
                        size="sm"
                        className="h-8 px-2"
                        onClick={() => window.open(sandbox.endpoint!, "_blank")}
                      >
                        <ExternalLink className="w-3 h-3" />
                      </Button>
                    </div>
                  )}
                </div>
              </Card>
            )
          })}
        </div>
      )}

      {/* List View */}
      {view === "list" && sandboxes.length > 0 && (
        <Card className="border border-border bg-card overflow-hidden">
          <table className="w-full">
            <thead>
              <tr className="border-b border-border bg-muted/50">
                <th className="px-4 py-2 text-left text-xs font-medium text-muted-foreground">Name</th>
                <th className="px-4 py-2 text-left text-xs font-medium text-muted-foreground">Status</th>
                <th className="px-4 py-2 text-left text-xs font-medium text-muted-foreground">Template</th>
                <th className="px-4 py-2 text-left text-xs font-medium text-muted-foreground">Resources</th>
                <th className="px-4 py-2 text-left text-xs font-medium text-muted-foreground">Isolation</th>
                <th className="px-4 py-2 text-right text-xs font-medium text-muted-foreground">Actions</th>
              </tr>
            </thead>
            <tbody>
              {sandboxes.map((sandbox) => (
                <tr key={sandbox.id} className="border-b border-border hover:bg-muted/30">
                  <td className="px-4 py-3 text-sm text-foreground">{sandbox.name}</td>
                  <td className="px-4 py-3">
                    <Badge variant="outline" className="text-xs">
                      <div className={`w-2 h-2 rounded-full mr-1.5 ${getStatusColor(sandbox.status)}`} />
                      {sandbox.status}
                    </Badge>
                  </td>
                  <td className="px-4 py-3 text-sm text-muted-foreground">{sandbox.template}</td>
                  <td className="px-4 py-3 text-sm text-muted-foreground">
                    <div className="flex flex-col text-xs gap-0.5">
                      <span>CPU: {formatCPU(sandbox.cpu_limit)}</span>
                      <span>Mem: {formatMemory(sandbox.memory_limit)}</span>
                      <span>Disk: {formatDisk(sandbox.disk_limit)}</span>
                    </div>
                  </td>
                  <td className="px-4 py-3 text-sm text-muted-foreground">{sandbox.isolation_level}</td>
                  <td className="px-4 py-3 text-right">
                    <DropdownMenu>
                      <DropdownMenuTrigger asChild>
                        <Button variant="ghost" size="icon" className="h-8 w-8">
                          <MoreVertical className="w-4 h-4" />
                        </Button>
                      </DropdownMenuTrigger>
                      <DropdownMenuContent align="end">
                        {sandbox.status === "stopped" && (
                          <DropdownMenuItem onClick={() => handleStart(sandbox.id)}>
                            <Play className="w-4 h-4 mr-2" />
                            Start
                          </DropdownMenuItem>
                        )}
                        {sandbox.status === "running" && (
                          <DropdownMenuItem onClick={() => handleStop(sandbox.id)}>
                            <Square className="w-4 h-4 mr-2" />
                            Stop
                          </DropdownMenuItem>
                        )}
                        <DropdownMenuItem onClick={() => handleDelete(sandbox.id)} className="text-muted-foreground">
                          <Trash2 className="w-4 h-4 mr-2" />
                          Delete
                        </DropdownMenuItem>
                      </DropdownMenuContent>
                    </DropdownMenu>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      )}

      {/* Create Sandbox Dialog */}
      <Dialog open={openDialog} onOpenChange={setOpenDialog}>
        <DialogContent className="max-w-2xl">
          <DialogHeader>
            <DialogTitle>Create New Sandbox</DialogTitle>
          </DialogHeader>
          <CreateSandboxWizard onComplete={() => setOpenDialog(false)} />
        </DialogContent>
      </Dialog>

      {/* Terminal Modal */}
      {terminalSandbox && (
        <SandboxTerminal
          endpoint={terminalSandbox.endpoint}
          apiKey={terminalSandbox.apiKey}
          sandboxId={terminalSandbox.id}
          sandboxType={terminalSandbox.type}
          isOpen={true}
          onClose={() => setTerminalSandbox(null)}
        />
      )}

      {/* Resources Modal */}
      {resourcesSandbox && (
        <SandboxResourcesModal
          endpoint={resourcesSandbox.endpoint}
          apiKey={resourcesSandbox.apiKey}
          sandboxId={resourcesSandbox.id}
          sandboxType={resourcesSandbox.type}
          isOpen={true}
          onClose={() => setResourcesSandbox(null)}
        />
      )}
    </div>
  )
}
