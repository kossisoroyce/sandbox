"use client"

import React, { useState } from "react"
import { Play, Clock } from "lucide-react"
import { Card } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { useRuns } from "@/hooks/use-runs"

export default function RunsPage() {
  const [statusFilter, setStatusFilter] = useState<"all" | "running" | "completed" | "failed">("all")
  const { runs, loading } = useRuns()

  const filteredRuns = statusFilter === "all" ? runs : runs.filter((r) => r.status === statusFilter)

  const formatDate = (dateStr: string) => {
    return new Date(dateStr).toLocaleString()
  }

  return (
    <div className="p-5 space-y-4">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-xl font-semibold text-foreground">Runs</h1>
          <p className="text-muted-foreground text-sm mt-1">Monitor agent executions</p>
        </div>
      </div>

      {/* Status Filter Tabs */}
      <div className="flex gap-2 border-b border-border pb-3">
        {(["all", "running", "completed", "failed"] as const).map((status) => (
          <Button
            key={status}
            variant={statusFilter === status ? "default" : "ghost"}
            size="sm"
            onClick={() => setStatusFilter(status)}
          >
            {status === "all" ? "All" : status.charAt(0).toUpperCase() + status.slice(1)}
          </Button>
        ))}
      </div>

      {/* Empty State */}
      {runs.length === 0 && !loading && (
        <Card className="p-8 border border-border bg-card">
          <div className="text-center">
            <Play className="w-10 h-10 mx-auto text-muted-foreground mb-3" />
            <h3 className="text-sm font-medium text-foreground mb-1">No runs yet</h3>
            <p className="text-xs text-muted-foreground">Execute an agent to see runs here</p>
          </div>
        </Card>
      )}

      {/* Loading State */}
      {loading && (
        <Card className="p-4 border border-border bg-card animate-pulse">
          <div className="h-4 bg-muted rounded w-1/4 mb-2" />
          <div className="h-3 bg-muted rounded w-1/2" />
        </Card>
      )}

      {/* Runs List */}
      {filteredRuns.length > 0 && (
        <Card className="border border-border bg-card overflow-hidden">
          <table className="w-full">
            <thead>
              <tr className="border-b border-border bg-muted/50">
                <th className="px-4 py-2 text-left text-xs font-medium text-muted-foreground">Run ID</th>
                <th className="px-4 py-2 text-left text-xs font-medium text-muted-foreground">Status</th>
                <th className="px-4 py-2 text-left text-xs font-medium text-muted-foreground">Started</th>
                <th className="px-4 py-2 text-left text-xs font-medium text-muted-foreground">Tokens</th>
              </tr>
            </thead>
            <tbody>
              {filteredRuns.map((run) => (
                <tr key={run.id} className="border-b border-border hover:bg-muted/30">
                  <td className="px-4 py-3 text-sm font-mono text-foreground">{run.id.slice(0, 12)}</td>
                  <td className="px-4 py-3">
                    <Badge variant="outline" className="text-xs">
                      <div className={`w-1.5 h-1.5 rounded-full mr-1.5 ${
                        run.status === "running" ? "bg-foreground animate-pulse" : 
                        run.status === "completed" ? "bg-foreground" : "bg-muted-foreground"
                      }`} />
                      {run.status}
                    </Badge>
                  </td>
                  <td className="px-4 py-3 text-sm text-muted-foreground flex items-center gap-1">
                    <Clock className="w-3 h-3" />
                    {formatDate(run.created_at)}
                  </td>
                  <td className="px-4 py-3 text-sm text-muted-foreground">
                    {run.tokens_used || 0}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      )}

      {/* No results for filter */}
      {filteredRuns.length === 0 && runs.length > 0 && !loading && (
        <Card className="p-6 border border-border bg-card">
          <p className="text-center text-sm text-muted-foreground">
            No {statusFilter} runs found
          </p>
        </Card>
      )}
    </div>
  )
}
