"use client"

import { useState } from "react"
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts"
import { Card } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Input } from "@/components/ui/input"
import { AlertCircle, Clock, Zap } from "lucide-react"
import { Badge } from "@/components/ui/badge"

const timeSeriesData = [
  { time: "00:00", avgTime: 1.2, errorRate: 0.2, throughput: 120 },
  { time: "04:00", avgTime: 1.1, errorRate: 0.15, throughput: 145 },
  { time: "08:00", avgTime: 2.1, errorRate: 1.8, throughput: 205 },
  { time: "12:00", avgTime: 3.4, errorRate: 2.1, throughput: 280 },
  { time: "16:00", avgTime: 2.8, errorRate: 1.5, throughput: 240 },
  { time: "20:00", avgTime: 1.6, errorRate: 0.8, throughput: 180 },
]

const toolExecutionData = [
  { tool: "fraud-detector", executions: 1240 },
  { tool: "risk-scorer", executions: 1150 },
  { tool: "db-query", executions: 890 },
  { tool: "email-sender", executions: 650 },
  { tool: "alert-system", executions: 420 },
]

const kpiData = [
  { label: "Avg Response Time", value: "2.35s", trend: "↓ 12%" },
  { label: "Error Rate", value: "1.2%", trend: "↑ 0.3%" },
  { label: "Throughput", value: "203 req/min", trend: "↑ 8%" },
  { label: "Active Sessions", value: "42", trend: "↔ 0%" },
]

export default function ObservabilityPage() {
  const [timeRange, setTimeRange] = useState("24h")

  return (
    <div className="p-5 space-y-5">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-xl font-semibold text-foreground">Observability Center</h1>
          <p className="text-muted-foreground mt-1">Monitor traces, metrics, and system performance in real-time.</p>
        </div>
        <div className="flex gap-2">
          {(["1h", "24h", "7d", "30d"] as const).map((range) => (
            <Button
              key={range}
              variant={timeRange === range ? "default" : "outline"}
              size="sm"
              onClick={() => setTimeRange(range)}
            >
              {range}
            </Button>
          ))}
        </div>
      </div>

      <Tabs defaultValue="metrics" className="space-y-6">
        <TabsList className="grid w-full max-w-md grid-cols-3">
          <TabsTrigger value="metrics">Metrics</TabsTrigger>
          <TabsTrigger value="traces">Traces</TabsTrigger>
          <TabsTrigger value="replay">Replay</TabsTrigger>
        </TabsList>

        {/* Metrics Tab */}
        <TabsContent value="metrics" className="space-y-6">
          {/* KPI Cards */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {kpiData.map((kpi, i) => (
              <Card key={i} className="p-4 bg-card border-border">
                <p className="text-xs text-muted-foreground">{kpi.label}</p>
                <p className="text-xl font-semibold text-foreground mt-1">{kpi.value}</p>
                <p className="text-xs mt-2 text-muted-foreground">
                  {kpi.trend}
                </p>
              </Card>
            ))}
          </div>

          {/* Time Series Charts */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Response Time */}
            <Card className="p-4 bg-card border-border">
              <h3 className="text-sm font-semibold text-foreground mb-3 flex items-center gap-2">
                <Clock className="w-4 h-4" />
                Response Time
              </h3>
              <ResponsiveContainer width="100%" height={200}>
                <LineChart data={timeSeriesData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#333333" />
                  <XAxis dataKey="time" stroke="#707070" fontSize={11} />
                  <YAxis stroke="#707070" fontSize={11} />
                  <Tooltip contentStyle={{ backgroundColor: "#1f1f1f", border: "1px solid #333333", fontSize: 12 }} />
                  <Line type="monotone" dataKey="avgTime" stroke="#a0a0a0" strokeWidth={2} dot={false} />
                </LineChart>
              </ResponsiveContainer>
            </Card>

            {/* Error Rate */}
            <Card className="p-4 bg-card border-border">
              <h3 className="text-sm font-semibold text-foreground mb-3 flex items-center gap-2">
                <AlertCircle className="w-4 h-4" />
                Error Rate
              </h3>
              <ResponsiveContainer width="100%" height={200}>
                <LineChart data={timeSeriesData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#333333" />
                  <XAxis dataKey="time" stroke="#707070" fontSize={11} />
                  <YAxis stroke="#707070" fontSize={11} />
                  <Tooltip contentStyle={{ backgroundColor: "#1f1f1f", border: "1px solid #333333", fontSize: 12 }} />
                  <Line type="monotone" dataKey="errorRate" stroke="#e8e8e8" strokeWidth={2} dot={false} />
                </LineChart>
              </ResponsiveContainer>
            </Card>
          </div>

          {/* Tool Execution Heatmap */}
          <Card className="p-4 bg-card border-border">
            <h3 className="text-sm font-semibold text-foreground mb-3 flex items-center gap-2">
              <Zap className="w-4 h-4" />
              Tool Execution Frequency
            </h3>
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={toolExecutionData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#333333" />
                <XAxis dataKey="tool" stroke="#707070" fontSize={10} />
                <YAxis stroke="#707070" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: "#1f1f1f", border: "1px solid #333333", fontSize: 12 }} />
                <Bar dataKey="executions" fill="#707070" />
              </BarChart>
            </ResponsiveContainer>
          </Card>
        </TabsContent>

        {/* Traces Tab */}
        <TabsContent value="traces" className="space-y-6">
          <Card className="p-6 bg-card border-border">
            <div className="space-y-4">
              <div>
                <label className="text-sm font-medium text-foreground">Trace Search</label>
                <Input placeholder="Search by trace ID, agent name, or tags..." className="mt-2" />
              </div>

              <div className="space-y-3">
                {Array.from({ length: 5 }).map((_, i) => (
                  <div
                    key={i}
                    className="p-4 bg-muted/50 rounded border border-border hover:border-muted-foreground/50 transition-all"
                  >
                    <div className="flex items-start justify-between gap-4">
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2 mb-1">
                          <p className="font-mono text-sm text-foreground">trace-{String(i + 1).padStart(5, "0")}</p>
                          <Badge variant="outline" className="text-xs">
                            {i % 2 === 0 ? "completed" : "running"}
                          </Badge>
                        </div>
                        <p className="text-xs text-muted-foreground">
                          {i % 3 === 0
                            ? "Banking Fraud Detector"
                            : i % 3 === 1
                              ? "Healthcare Diagnostics"
                              : "Customer Support"}
                        </p>
                        <p className="text-xs text-muted-foreground mt-1">
                          {1.2 + i * 0.3}s • {Math.floor(Math.random() * 500) + 100} tokens
                        </p>
                      </div>
                      <Button variant="ghost" size="sm">
                        View
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </Card>
        </TabsContent>

        {/* Replay Tab */}
        <TabsContent value="replay" className="space-y-6">
          <Card className="p-6 bg-card border-border">
            <div className="space-y-4">
              <h3 className="text-lg font-semibold text-foreground">Execution Replay</h3>
              <p className="text-sm text-muted-foreground">
                Select a trace to replay and inspect state changes step-by-step.
              </p>

              <div className="space-y-3 mt-4">
                {Array.from({ length: 3 }).map((_, i) => (
                  <div
                    key={i}
                    className="p-4 bg-muted/50 rounded border border-border hover:border-muted-foreground/50 cursor-pointer transition-all group"
                  >
                    <div className="flex items-center justify-between mb-2">
                      <p className="font-mono text-sm text-foreground">
                        trace-{String(i + 1).padStart(5, "0")}
                      </p>
                      <Button variant="ghost" size="sm">
                        <span className="text-xs">Play Replay</span>
                      </Button>
                    </div>
                    <div className="w-full bg-muted rounded-full h-1 overflow-hidden">
                      <div className="bg-primary h-full rounded-full" style={{ width: `${(i + 1) * 30}%` }} />
                    </div>
                    <p className="text-xs text-muted-foreground mt-2">{(i + 1) * 5} / 15 steps</p>
                  </div>
                ))}
              </div>
            </div>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  )
}
