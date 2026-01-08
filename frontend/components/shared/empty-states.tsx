"use client"

import { motion } from "framer-motion"
import { 
  Box, 
  Zap, 
  Play, 
  Layout, 
  Search, 
  FileQuestion,
  AlertCircle,
  Plus,
  RefreshCw,
} from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"

interface EmptyStateProps {
  icon?: React.ReactNode
  title: string
  description: string
  action?: {
    label: string
    onClick: () => void
    icon?: React.ReactNode
  }
  secondaryAction?: {
    label: string
    onClick: () => void
  }
}

export function EmptyState({ icon, title, description, action, secondaryAction }: EmptyStateProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      className="flex items-center justify-center py-16"
    >
      <Card className="max-w-md w-full p-8 text-center border-dashed border-2">
        {icon && (
          <motion.div
            initial={{ scale: 0.8 }}
            animate={{ scale: 1 }}
            transition={{ delay: 0.1, type: "spring", stiffness: 200 }}
            className="mx-auto w-16 h-16 bg-muted rounded-full flex items-center justify-center mb-6"
          >
            {icon}
          </motion.div>
        )}
        <h3 className="text-xl font-semibold text-foreground mb-2">{title}</h3>
        <p className="text-sm text-muted-foreground mb-6">{description}</p>
        <div className="flex flex-col sm:flex-row gap-3 justify-center">
          {action && (
            <Button onClick={action.onClick} className="gap-2">
              {action.icon || <Plus className="w-4 h-4" />}
              {action.label}
            </Button>
          )}
          {secondaryAction && (
            <Button variant="outline" onClick={secondaryAction.onClick}>
              {secondaryAction.label}
            </Button>
          )}
        </div>
      </Card>
    </motion.div>
  )
}

// ============ Pre-built Empty States ============

interface PrebuiltEmptyStateProps {
  onAction?: () => void
}

export function EmptySandboxes({ onAction }: PrebuiltEmptyStateProps) {
  return (
    <EmptyState
      icon={<Box className="w-8 h-8 text-muted-foreground" />}
      title="No sandboxes yet"
      description="Create your first sandbox to start deploying AI agents in isolated environments."
      action={
        onAction
          ? { label: "Create Sandbox", onClick: onAction, icon: <Plus className="w-4 h-4" /> }
          : undefined
      }
    />
  )
}

export function EmptyAgents({ onAction }: PrebuiltEmptyStateProps) {
  return (
    <EmptyState
      icon={<Zap className="w-8 h-8 text-muted-foreground" />}
      title="No agents configured"
      description="Create your first AI agent to start automating tasks and workflows."
      action={
        onAction
          ? { label: "Create Agent", onClick: onAction, icon: <Plus className="w-4 h-4" /> }
          : undefined
      }
    />
  )
}

export function EmptyRuns({ onAction }: PrebuiltEmptyStateProps) {
  return (
    <EmptyState
      icon={<Play className="w-8 h-8 text-muted-foreground" />}
      title="No runs recorded"
      description="Start an agent run to see execution history and traces here."
      action={
        onAction
          ? { label: "Start Run", onClick: onAction, icon: <Play className="w-4 h-4" /> }
          : undefined
      }
    />
  )
}

export function EmptyTemplates() {
  return (
    <EmptyState
      icon={<Layout className="w-8 h-8 text-muted-foreground" />}
      title="No templates available"
      description="Templates help you quickly set up sandboxes for common use cases."
    />
  )
}

export function EmptySearchResults({ query, onClear }: { query: string; onClear?: () => void }) {
  return (
    <EmptyState
      icon={<Search className="w-8 h-8 text-muted-foreground" />}
      title="No results found"
      description={`No matches for "${query}". Try adjusting your search terms.`}
      action={onClear ? { label: "Clear Search", onClick: onClear, icon: <RefreshCw className="w-4 h-4" /> } : undefined}
    />
  )
}

export function EmptyData({ onRetry }: { onRetry?: () => void }) {
  return (
    <EmptyState
      icon={<FileQuestion className="w-8 h-8 text-muted-foreground" />}
      title="No data available"
      description="There's nothing to display here yet. Check back later."
      action={onRetry ? { label: "Refresh", onClick: onRetry, icon: <RefreshCw className="w-4 h-4" /> } : undefined}
    />
  )
}

export function ErrorState({ message, onRetry }: { message?: string; onRetry?: () => void }) {
  return (
    <EmptyState
      icon={<AlertCircle className="w-8 h-8 text-destructive" />}
      title="Something went wrong"
      description={message || "An error occurred while loading data. Please try again."}
      action={onRetry ? { label: "Try Again", onClick: onRetry, icon: <RefreshCw className="w-4 h-4" /> } : undefined}
    />
  )
}

// ============ Inline Empty State ============

interface InlineEmptyProps {
  message: string
  action?: {
    label: string
    onClick: () => void
  }
}

export function InlineEmpty({ message, action }: InlineEmptyProps) {
  return (
    <div className="flex items-center justify-center gap-4 py-8 text-muted-foreground">
      <span className="text-sm">{message}</span>
      {action && (
        <Button variant="link" size="sm" onClick={action.onClick} className="text-primary">
          {action.label}
        </Button>
      )}
    </div>
  )
}
