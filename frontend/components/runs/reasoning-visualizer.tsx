"use client"

import { useState } from "react"
import { motion, AnimatePresence } from "framer-motion"
import {
  Eye,
  Brain,
  ListChecks,
  Zap,
  MessageSquare,
  ChevronDown,
  ChevronRight,
  Clock,
  CheckCircle2,
  AlertCircle,
  Loader2,
  Code,
  FileJson,
} from "lucide-react"
import { Card } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { ScrollArea } from "@/components/ui/scroll-area"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"

// ============ Types ============

interface ReasoningStep {
  id: string
  phase: "observe" | "think" | "plan" | "act" | "reflect"
  status: "pending" | "running" | "success" | "failed"
  timestamp: string
  duration?: number
  tokens?: number
  content: {
    observation?: string
    thought?: string
    plan?: string[]
    action?: {
      name: string
      input: Record<string, unknown>
    }
    actionResult?: {
      success: boolean
      output: unknown
      error?: string
    }
    reflection?: string
  }
}

interface ReasoningVisualizerProps {
  steps: ReasoningStep[]
  currentStepIndex?: number
  isLive?: boolean
}

// ============ Phase Config ============

const phaseConfig = {
  observe: {
    icon: Eye,
    label: "Observe",
    color: "text-foreground",
    bgColor: "bg-muted",
    borderColor: "border-border",
    description: "Gathering information from the environment",
  },
  think: {
    icon: Brain,
    label: "Think",
    color: "text-muted-foreground",
    bgColor: "bg-muted/50",
    borderColor: "border-border",
    description: "Reasoning about the current state",
  },
  plan: {
    icon: ListChecks,
    label: "Plan",
    color: "text-foreground",
    bgColor: "bg-muted",
    borderColor: "border-border",
    description: "Creating a plan of action",
  },
  act: {
    icon: Zap,
    label: "Act",
    color: "text-foreground",
    bgColor: "bg-primary/10",
    borderColor: "border-border",
    description: "Executing an action",
  },
  reflect: {
    icon: MessageSquare,
    label: "Reflect",
    color: "text-muted-foreground",
    bgColor: "bg-muted/30",
    borderColor: "border-border",
    description: "Evaluating the result",
  },
}

// ============ Main Component ============

export function ReasoningVisualizer({ steps, currentStepIndex, isLive }: ReasoningVisualizerProps) {
  const [expandedSteps, setExpandedSteps] = useState<Set<string>>(new Set())
  const [viewMode, setViewMode] = useState<"timeline" | "tree">("timeline")

  const toggleStep = (stepId: string) => {
    const newExpanded = new Set(expandedSteps)
    if (newExpanded.has(stepId)) {
      newExpanded.delete(stepId)
    } else {
      newExpanded.add(stepId)
    }
    setExpandedSteps(newExpanded)
  }

  const expandAll = () => {
    setExpandedSteps(new Set(steps.map((s) => s.id)))
  }

  const collapseAll = () => {
    setExpandedSteps(new Set())
  }

  return (
    <div className="space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <h3 className="text-lg font-semibold text-foreground">Agent Reasoning</h3>
          {isLive && (
            <Badge className="bg-muted text-muted-foreground border-border gap-1">
              <span className="w-2 h-2 bg-muted-foreground rounded-full animate-pulse" />
              Live
            </Badge>
          )}
        </div>
        <div className="flex items-center gap-2">
          <Button variant="ghost" size="sm" onClick={expandAll}>
            Expand All
          </Button>
          <Button variant="ghost" size="sm" onClick={collapseAll}>
            Collapse All
          </Button>
        </div>
      </div>

      {/* Timeline View */}
      <ScrollArea className="h-[600px] pr-4">
        <div className="relative">
          {/* Vertical line */}
          <div className="absolute left-6 top-0 bottom-0 w-0.5 bg-border" />

          {/* Steps */}
          <div className="space-y-4">
            <AnimatePresence>
              {steps.map((step, index) => (
                <ReasoningStepCard
                  key={step.id}
                  step={step}
                  index={index}
                  isExpanded={expandedSteps.has(step.id)}
                  isCurrent={index === currentStepIndex}
                  onToggle={() => toggleStep(step.id)}
                />
              ))}
            </AnimatePresence>
          </div>
        </div>
      </ScrollArea>
    </div>
  )
}

// ============ Step Card ============

interface ReasoningStepCardProps {
  step: ReasoningStep
  index: number
  isExpanded: boolean
  isCurrent: boolean
  onToggle: () => void
}

function ReasoningStepCard({ step, index, isExpanded, isCurrent, onToggle }: ReasoningStepCardProps) {
  const config = phaseConfig[step.phase]
  const Icon = config.icon

  const StatusIcon = {
    pending: Clock,
    running: Loader2,
    success: CheckCircle2,
    failed: AlertCircle,
  }[step.status]

  return (
    <motion.div
      initial={{ opacity: 0, x: -20 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay: index * 0.05 }}
      className="relative pl-14"
    >
      {/* Phase icon on timeline */}
      <div
        className={`absolute left-3 w-7 h-7 rounded-full ${config.bgColor} ${config.borderColor} border-2 flex items-center justify-center z-10`}
      >
        <Icon className={`w-3.5 h-3.5 ${config.color}`} />
      </div>

      {/* Card */}
      <Card
        className={`overflow-hidden transition-all ${
          isCurrent ? "ring-2 ring-primary" : ""
        } ${isExpanded ? "bg-card" : "bg-card/50"}`}
      >
        {/* Header */}
        <button
          onClick={onToggle}
          className="w-full px-4 py-3 flex items-center justify-between hover:bg-muted/50 transition-colors"
        >
          <div className="flex items-center gap-3">
            <Badge className={`${config.bgColor} ${config.color} border-0`}>
              {config.label}
            </Badge>
            <span className="text-sm text-muted-foreground">Step {index + 1}</span>
            {step.duration && (
              <span className="text-xs text-muted-foreground flex items-center gap-1">
                <Clock className="w-3 h-3" />
                {(step.duration / 1000).toFixed(2)}s
              </span>
            )}
            {step.tokens && (
              <span className="text-xs text-muted-foreground">{step.tokens} tokens</span>
            )}
          </div>

          <div className="flex items-center gap-2">
            <StatusIcon
              className={`w-4 h-4 ${
                step.status === "success"
                  ? "text-foreground"
                  : step.status === "failed"
                    ? "text-destructive"
                    : step.status === "running"
                      ? "text-muted-foreground animate-spin"
                      : "text-muted-foreground"
              }`}
            />
            {isExpanded ? (
              <ChevronDown className="w-4 h-4 text-muted-foreground" />
            ) : (
              <ChevronRight className="w-4 h-4 text-muted-foreground" />
            )}
          </div>
        </button>

        {/* Content */}
        <AnimatePresence>
          {isExpanded && (
            <motion.div
              initial={{ height: 0, opacity: 0 }}
              animate={{ height: "auto", opacity: 1 }}
              exit={{ height: 0, opacity: 0 }}
              transition={{ duration: 0.2 }}
            >
              <div className="px-4 pb-4 pt-2 border-t border-border space-y-4">
                <StepContent step={step} />
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </Card>
    </motion.div>
  )
}

// ============ Step Content ============

function StepContent({ step }: { step: ReasoningStep }) {
  const { content } = step

  return (
    <Tabs defaultValue="formatted" className="w-full">
      <TabsList className="grid w-full max-w-[200px] grid-cols-2">
        <TabsTrigger value="formatted">Formatted</TabsTrigger>
        <TabsTrigger value="raw">Raw</TabsTrigger>
      </TabsList>

      <TabsContent value="formatted" className="mt-4 space-y-4">
        {/* Observation */}
        {content.observation && (
          <div>
            <p className="text-xs font-semibold text-muted-foreground uppercase mb-2">
              Observation
            </p>
            <p className="text-sm text-foreground bg-muted/30 p-3 rounded-lg">
              {content.observation}
            </p>
          </div>
        )}

        {/* Thought */}
        {content.thought && (
          <div>
            <p className="text-xs font-semibold text-muted-foreground uppercase mb-2">
              Thought
            </p>
            <p className="text-sm text-foreground bg-muted p-3 rounded-lg border border-border">
              {content.thought}
            </p>
          </div>
        )}

        {/* Plan */}
        {content.plan && content.plan.length > 0 && (
          <div>
            <p className="text-xs font-semibold text-muted-foreground uppercase mb-2">
              Plan
            </p>
            <ol className="list-decimal list-inside space-y-1 text-sm text-foreground bg-muted p-3 rounded-lg border border-border">
              {content.plan.map((item, i) => (
                <li key={i}>{item}</li>
              ))}
            </ol>
          </div>
        )}

        {/* Action */}
        {content.action && (
          <div>
            <p className="text-xs font-semibold text-muted-foreground uppercase mb-2">
              Action
            </p>
            <div className="bg-muted p-3 rounded-lg border border-border">
              <div className="flex items-center gap-2 mb-2">
                <Code className="w-4 h-4 text-foreground" />
                <span className="font-mono text-sm font-semibold text-foreground">
                  {content.action.name}
                </span>
              </div>
              <pre className="text-xs text-foreground/80 overflow-x-auto">
                {JSON.stringify(content.action.input, null, 2)}
              </pre>
            </div>
          </div>
        )}

        {/* Action Result */}
        {content.actionResult && (
          <div>
            <p className="text-xs font-semibold text-muted-foreground uppercase mb-2">
              Result
            </p>
            <div
              className={`p-3 rounded-lg border ${
                content.actionResult.success
                  ? "bg-muted border-border"
                  : "bg-destructive/10 border-destructive/20"
              }`}
            >
              {content.actionResult.error ? (
                <p className="text-sm text-destructive">{content.actionResult.error}</p>
              ) : (
                <pre className="text-xs text-foreground/80 overflow-x-auto">
                  {JSON.stringify(content.actionResult.output, null, 2)}
                </pre>
              )}
            </div>
          </div>
        )}

        {/* Reflection */}
        {content.reflection && (
          <div>
            <p className="text-xs font-semibold text-muted-foreground uppercase mb-2">
              Reflection
            </p>
            <p className="text-sm text-foreground bg-muted p-3 rounded-lg border border-border">
              {content.reflection}
            </p>
          </div>
        )}
      </TabsContent>

      <TabsContent value="raw" className="mt-4">
        <div className="bg-muted/30 p-3 rounded-lg">
          <div className="flex items-center gap-2 mb-2">
            <FileJson className="w-4 h-4 text-muted-foreground" />
            <span className="text-xs text-muted-foreground">JSON</span>
          </div>
          <pre className="text-xs text-foreground/80 overflow-x-auto">
            {JSON.stringify(content, null, 2)}
          </pre>
        </div>
      </TabsContent>
    </Tabs>
  )
}

// ============ Compact Visualizer ============

interface CompactReasoningProps {
  steps: ReasoningStep[]
}

export function CompactReasoningVisualizer({ steps }: CompactReasoningProps) {
  return (
    <div className="flex items-center gap-1 flex-wrap">
      {steps.map((step, index) => {
        const config = phaseConfig[step.phase]
        const Icon = config.icon

        return (
          <motion.div
            key={step.id}
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            transition={{ delay: index * 0.05 }}
            className={`w-8 h-8 rounded-lg ${config.bgColor} ${config.borderColor} border flex items-center justify-center`}
            title={`${config.label}: ${step.status}`}
          >
            <Icon className={`w-4 h-4 ${config.color}`} />
          </motion.div>
        )
      })}
    </div>
  )
}
