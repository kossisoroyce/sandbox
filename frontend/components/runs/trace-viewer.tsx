"use client"

import { ChevronDown, CheckCircle2, AlertCircle, Code2, Eye, Brain, ClipboardList, Zap, MessageSquare, type LucideIcon } from "lucide-react"
import { useState } from "react"
import { Card } from "@/components/ui/card"

interface ExecutionStep {
  id: string
  phase: "observe" | "think" | "plan" | "act" | "reflect"
  duration: number
  tokens: number
  status: "success" | "failed"
}

interface Run {
  id: string
  sandbox: string
  agent: string
  status: "completed" | "running" | "failed"
  steps: number
  duration: number
  tokensUsed: number
  startedAt: string
  executionSteps?: ExecutionStep[]
}

interface TraceViewerProps {
  run: Run
}

const phaseIcons: Record<string, LucideIcon> = {
  observe: Eye,
  think: Brain,
  plan: ClipboardList,
  act: Zap,
  reflect: MessageSquare,
}

export function TraceViewer({ run }: TraceViewerProps) {
  const [expandedSteps, setExpandedSteps] = useState<Set<string>>(new Set())

  const toggleStep = (stepId: string) => {
    const newExpanded = new Set(expandedSteps)
    if (newExpanded.has(stepId)) {
      newExpanded.delete(stepId)
    } else {
      newExpanded.add(stepId)
    }
    setExpandedSteps(newExpanded)
  }

  const formatDuration = (ms: number) => {
    const seconds = (ms / 1000).toFixed(1)
    return `${seconds}s`
  }

  const mockInput = {
    query: "Check transaction for fraud",
    amount: 5000,
    merchant: "Unknown Online Store",
  }

  const mockOutput = {
    decision: "flag_for_review",
    riskScore: 0.78,
    reason: "High-risk merchant and unusual amount",
  }

  return (
    <div className="space-y-6">
      {/* Summary */}
      <Card className="p-6 bg-muted/30 border-border">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div>
            <p className="text-xs text-muted-foreground">Status</p>
            <p className="text-sm font-semibold text-foreground capitalize mt-1">{run.status}</p>
          </div>
          <div>
            <p className="text-xs text-muted-foreground">Total Duration</p>
            <p className="text-sm font-semibold text-foreground mt-1">{formatDuration(run.duration)}</p>
          </div>
          <div>
            <p className="text-xs text-muted-foreground">Steps</p>
            <p className="text-sm font-semibold text-foreground mt-1">{run.steps}</p>
          </div>
          <div>
            <p className="text-xs text-muted-foreground">Tokens Used</p>
            <p className="text-sm font-semibold text-foreground mt-1">{run.tokensUsed}</p>
          </div>
        </div>
      </Card>

      {/* Execution Timeline */}
      <div>
        <h3 className="text-lg font-semibold text-foreground mb-4">Execution Timeline</h3>
        <div className="space-y-3">
          {run.executionSteps?.map((step, index) => {
            const isExpanded = expandedSteps.has(step.id)
            const isLeft = index % 2 === 0

            return (
              <div key={step.id} className={`flex ${isLeft ? "flex-row" : "flex-row-reverse"}`}>
                {/* Content */}
                <div className={`flex-1 ${isLeft ? "pr-8" : "pl-8"}`}>
                  <Card
                    className={`p-4 border-2 transition-all cursor-pointer ${
                      isExpanded ? "border-primary bg-primary/5" : "border-border hover:border-primary/50"
                    }`}
                    onClick={() => toggleStep(step.id)}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-2">
                          {(() => {
                          const PhaseIcon = phaseIcons[step.phase]
                          return PhaseIcon ? <PhaseIcon className="w-4 h-4 text-primary" /> : null
                        })()}
                          <p className="font-semibold text-foreground capitalize">{step.phase}</p>
                        </div>
                        <div className="flex items-center gap-4 text-xs text-muted-foreground">
                          <span>Duration: {formatDuration(step.duration)}</span>
                          <span>Tokens: {step.tokens}</span>
                        </div>
                      </div>

                      <div className="flex items-center gap-2">
                        {step.status === "success" ? (
                          <CheckCircle2 className="w-5 h-5 text-foreground flex-shrink-0" />
                        ) : (
                          <AlertCircle className="w-5 h-5 text-destructive flex-shrink-0" />
                        )}
                        <ChevronDown
                          className={`w-4 h-4 text-muted-foreground transition-transform ${
                            isExpanded ? "rotate-180" : ""
                          }`}
                        />
                      </div>
                    </div>

                    {/* Expanded Content */}
                    {isExpanded && (
                      <div className="mt-4 pt-4 border-t border-border space-y-3">
                        {/* Input/Output */}
                        <div>
                          <p className="text-xs font-semibold text-foreground flex items-center gap-1 mb-2">
                            <Code2 className="w-3 h-3" />
                            Input / Output
                          </p>
                          <div className="grid grid-cols-2 gap-2 text-xs">
                            <div className="bg-background/50 p-2 rounded font-mono text-muted-foreground">
                              <p className="font-semibold text-foreground mb-1">Input:</p>
                              <pre className="text-xs overflow-auto">{JSON.stringify(mockInput, null, 2)}</pre>
                            </div>
                            <div className="bg-background/50 p-2 rounded font-mono text-muted-foreground">
                              <p className="font-semibold text-foreground mb-1">Output:</p>
                              <pre className="text-xs overflow-auto">{JSON.stringify(mockOutput, null, 2)}</pre>
                            </div>
                          </div>
                        </div>
                      </div>
                    )}
                  </Card>
                </div>

                {/* Timeline Marker */}
                <div className="flex flex-col items-center w-8">
                  <div className="w-4 h-4 rounded-full bg-primary border-4 border-background" />
                  {index < (run.executionSteps?.length || 0) - 1 && (
                    <div className="w-1 h-12 bg-gradient-to-b from-primary to-muted mt-1 mb-1" />
                  )}
                </div>
              </div>
            )
          })}
        </div>
      </div>

      {/* Memory Operations */}
      <Card className="p-6 bg-muted/30 border-border">
        <h4 className="font-semibold text-foreground mb-3">Memory Operations</h4>
        <div className="space-y-2 text-sm text-foreground">
          <div className="flex justify-between">
            <span>Store: Transaction context</span>
            <span className="text-muted-foreground">↑ 240 tokens</span>
          </div>
          <div className="flex justify-between">
            <span>Store: Risk assessment</span>
            <span className="text-muted-foreground">↑ 180 tokens</span>
          </div>
          <div className="flex justify-between">
            <span>Retrieve: Historical patterns</span>
            <span className="text-muted-foreground">↓ 120 tokens</span>
          </div>
        </div>
      </Card>
    </div>
  )
}
