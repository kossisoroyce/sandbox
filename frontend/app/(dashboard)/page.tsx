"use client"

import { useRouter } from "next/navigation"
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts"
import { Activity, Zap, CheckCircle2, Box, Play } from "lucide-react"
import { Card } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { useSandboxes } from "@/hooks/use-sandboxes"
import { useAgents } from "@/hooks/use-agents"
import { useRuns } from "@/hooks/use-runs"

export default function Dashboard() {
  const router = useRouter()
  const { sandboxes, loading: sandboxesLoading } = useSandboxes()
  const { agents, loading: agentsLoading } = useAgents()
  const { runs, loading: runsLoading } = useRuns()

  const activeSandboxes = sandboxes.filter((s) => s.status === "running").length
  const totalAgents = agents.length
  const totalRuns = runs.length
  const completedRuns = runs.filter((r) => r.status === "completed").length
  const completionRate = totalRuns > 0 ? Math.round((completedRuns / totalRuns) * 100) : 0

  const isLoading = sandboxesLoading || agentsLoading || runsLoading

  return (
    <div className="p-5 space-y-5">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-xl font-semibold text-foreground">Dashboard</h1>
          <p className="text-muted-foreground text-sm mt-1">Platform overview and metrics</p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="sm" onClick={() => router.push("/runs")}>
            View Runs
          </Button>
          <Button size="sm" onClick={() => router.push("/agents")}>
            New Agent
          </Button>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card className="p-4 border border-border bg-card">
          <div className="flex items-start justify-between">
            <div>
              <p className="text-xs text-muted-foreground">Active Sandboxes</p>
              <p className="text-xl font-semibold text-foreground mt-1">
                {isLoading ? "-" : activeSandboxes}
              </p>
            </div>
            <div className="p-1.5 bg-muted rounded-md">
              <Box className="w-4 h-4 text-muted-foreground" />
            </div>
          </div>
          <p className="mt-3 text-xs text-muted-foreground">
            {sandboxes.length} total sandboxes
          </p>
        </Card>

        <Card className="p-4 border border-border bg-card">
          <div className="flex items-start justify-between">
            <div>
              <p className="text-xs text-muted-foreground">Total Agents</p>
              <p className="text-xl font-semibold text-foreground mt-1">
                {isLoading ? "-" : totalAgents}
              </p>
            </div>
            <div className="p-1.5 bg-muted rounded-md">
              <Zap className="w-4 h-4 text-muted-foreground" />
            </div>
          </div>
          <p className="mt-3 text-xs text-muted-foreground">
            Configured agents
          </p>
        </Card>

        <Card className="p-4 border border-border bg-card">
          <div className="flex items-start justify-between">
            <div>
              <p className="text-xs text-muted-foreground">Total Runs</p>
              <p className="text-xl font-semibold text-foreground mt-1">
                {isLoading ? "-" : totalRuns}
              </p>
            </div>
            <div className="p-1.5 bg-muted rounded-md">
              <Play className="w-4 h-4 text-muted-foreground" />
            </div>
          </div>
          <p className="mt-3 text-xs text-muted-foreground">
            {completedRuns} completed
          </p>
        </Card>

        <Card className="p-4 border border-border bg-card">
          <div className="flex items-start justify-between">
            <div>
              <p className="text-xs text-muted-foreground">Completion Rate</p>
              <p className="text-xl font-semibold text-foreground mt-1">
                {isLoading ? "-" : `${completionRate}%`}
              </p>
            </div>
            <div className="p-1.5 bg-muted rounded-md">
              <CheckCircle2 className="w-4 h-4 text-muted-foreground" />
            </div>
          </div>
          <p className="mt-3 text-xs text-muted-foreground">
            Success rate
          </p>
        </Card>
      </div>

      {/* Content Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Recent Sandboxes */}
        <Card className="p-4 border border-border bg-card">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-semibold text-foreground">Recent Sandboxes</h3>
            <Button variant="ghost" size="sm" onClick={() => router.push("/sandboxes")}>
              View all
            </Button>
          </div>
          {sandboxes.length === 0 ? (
            <div className="py-8 text-center">
              <Box className="w-8 h-8 mx-auto text-muted-foreground mb-2" />
              <p className="text-sm text-muted-foreground">No sandboxes yet</p>
              <Button variant="outline" size="sm" className="mt-3" onClick={() => router.push("/sandboxes")}>
                Create Sandbox
              </Button>
            </div>
          ) : (
            <div className="space-y-2">
              {sandboxes.slice(0, 5).map((sandbox) => (
                <div
                  key={sandbox.id}
                  className="flex items-center justify-between p-2 rounded-md hover:bg-muted/50 cursor-pointer"
                  onClick={() => router.push(`/sandboxes`)}
                >
                  <div className="flex items-center gap-2">
                    <div className={`w-2 h-2 rounded-full ${sandbox.status === "running" ? "bg-foreground" : "bg-muted-foreground"}`} />
                    <span className="text-sm text-foreground">{sandbox.name}</span>
                  </div>
                  <span className="text-xs text-muted-foreground capitalize">{sandbox.status}</span>
                </div>
              ))}
            </div>
          )}
        </Card>

        {/* Recent Runs */}
        <Card className="p-4 border border-border bg-card">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-semibold text-foreground">Recent Runs</h3>
            <Button variant="ghost" size="sm" onClick={() => router.push("/runs")}>
              View all
            </Button>
          </div>
          {runs.length === 0 ? (
            <div className="py-8 text-center">
              <Activity className="w-8 h-8 mx-auto text-muted-foreground mb-2" />
              <p className="text-sm text-muted-foreground">No runs yet</p>
              <p className="text-xs text-muted-foreground mt-1">Execute an agent to see runs here</p>
            </div>
          ) : (
            <div className="space-y-2">
              {runs.slice(0, 5).map((run) => (
                <div
                  key={run.id}
                  className="flex items-center justify-between p-2 rounded-md hover:bg-muted/50 cursor-pointer"
                  onClick={() => router.push(`/runs`)}
                >
                  <div className="flex items-center gap-2">
                    <div className={`w-2 h-2 rounded-full ${run.status === "completed" ? "bg-foreground" : run.status === "running" ? "bg-muted-foreground animate-pulse" : "bg-muted-foreground"}`} />
                    <span className="text-sm text-foreground font-mono">{run.id.slice(0, 8)}</span>
                  </div>
                  <span className="text-xs text-muted-foreground capitalize">{run.status}</span>
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>
    </div>
  )
}
