"use client"

import { useState } from "react"
import { Plus, Brain, Zap, GitBranch, MoreVertical, Play, Trash2 } from "lucide-react"
import { Card } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog"
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from "@/components/ui/dropdown-menu"
import { CreateAgentWizard } from "@/components/agents/create-agent-wizard"
import { useAgents } from "@/hooks/use-agents"

const typeIcons: Record<string, typeof Brain> = {
  react: Brain,
  planner: Zap,
  graph: GitBranch,
}

export default function AgentsPage() {
  const [openDialog, setOpenDialog] = useState(false)
  const { agents, loading, deleteAgent } = useAgents()

  const handleDelete = async (id: string) => {
    try {
      await deleteAgent(id)
    } catch (error) {
      console.error("Failed to delete agent:", error)
    }
  }

  return (
    <div className="p-5 space-y-4">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-xl font-semibold text-foreground">Agents</h1>
          <p className="text-muted-foreground text-sm mt-1">Configure and manage AI agents</p>
        </div>
        <Button size="sm" onClick={() => setOpenDialog(true)}>
          <Plus className="w-4 h-4 mr-1" />
          Create Agent
        </Button>
      </div>

      {/* Empty State */}
      {agents.length === 0 && !loading && (
        <Card className="p-8 border border-border bg-card">
          <div className="text-center">
            <Brain className="w-10 h-10 mx-auto text-muted-foreground mb-3" />
            <h3 className="text-sm font-medium text-foreground mb-1">No agents</h3>
            <p className="text-xs text-muted-foreground mb-4">Create your first agent to get started</p>
            <Button size="sm" onClick={() => setOpenDialog(true)}>
              <Plus className="w-4 h-4 mr-1" />
              Create Agent
            </Button>
          </div>
        </Card>
      )}

      {/* Loading State */}
      {loading && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {[1, 2].map((i) => (
            <Card key={i} className="p-4 border border-border bg-card animate-pulse">
              <div className="h-4 bg-muted rounded w-3/4 mb-2" />
              <div className="h-3 bg-muted rounded w-1/2 mb-4" />
              <div className="h-6 bg-muted rounded w-1/3" />
            </Card>
          ))}
        </div>
      )}

      {/* Agent Cards */}
      {agents.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {agents.map((agent) => {
            const TypeIcon = typeIcons[agent.type] || Brain
            return (
              <Card key={agent.id} className="border border-border bg-card hover:border-muted-foreground/50 transition-colors">
                <div className="p-4 space-y-3">
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex-1 min-w-0">
                      <h3 className="font-medium text-foreground truncate text-sm">{agent.name}</h3>
                      <p className="text-xs text-muted-foreground mt-1">{agent.description || "No description"}</p>
                    </div>
                    <DropdownMenu>
                      <DropdownMenuTrigger asChild>
                        <Button variant="ghost" size="icon" className="h-8 w-8">
                          <MoreVertical className="w-4 h-4" />
                        </Button>
                      </DropdownMenuTrigger>
                      <DropdownMenuContent align="end">
                        <DropdownMenuItem>
                          <Play className="w-4 h-4 mr-2" />
                          Run
                        </DropdownMenuItem>
                        <DropdownMenuItem onClick={() => handleDelete(agent.id)} className="text-muted-foreground">
                          <Trash2 className="w-4 h-4 mr-2" />
                          Delete
                        </DropdownMenuItem>
                      </DropdownMenuContent>
                    </DropdownMenu>
                  </div>

                  <div className="flex items-center gap-2">
                    <Badge variant="outline" className="text-xs gap-1">
                      <TypeIcon className="w-3 h-3" />
                      {agent.type}
                    </Badge>
                    <Badge variant="outline" className="text-xs">
                      {agent.model}
                    </Badge>
                  </div>

                  {agent.tools && agent.tools.length > 0 && (
                    <div className="pt-2 border-t border-border">
                      <p className="text-xs text-muted-foreground mb-1.5">Tools</p>
                      <div className="flex flex-wrap gap-1">
                        {agent.tools.slice(0, 3).map((tool, i) => (
                          <Badge key={i} variant="secondary" className="text-xs">
                            {tool}
                          </Badge>
                        ))}
                        {agent.tools.length > 3 && (
                          <Badge variant="secondary" className="text-xs">
                            +{agent.tools.length - 3}
                          </Badge>
                        )}
                      </div>
                    </div>
                  )}
                </div>
              </Card>
            )
          })}
        </div>
      )}

      {/* Create Agent Dialog */}
      <Dialog open={openDialog} onOpenChange={setOpenDialog}>
        <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>Create New Agent</DialogTitle>
          </DialogHeader>
          <CreateAgentWizard onComplete={() => setOpenDialog(false)} />
        </DialogContent>
      </Dialog>
    </div>
  )
}
