"use client"

import { useState, useEffect } from "react"
import { motion, AnimatePresence } from "framer-motion"
import { 
  X, 
  ChevronRight, 
  ChevronLeft,
  Box,
  Zap,
  Play,
  Eye,
  CheckCircle2,
  Sparkles,
} from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"

interface OnboardingStep {
  id: string
  title: string
  description: string
  icon: React.ReactNode
  tip?: string
}

const onboardingSteps: OnboardingStep[] = [
  {
    id: "welcome",
    title: "Welcome to SBaaS",
    description: "Your enterprise AI agent sandbox platform. Let's take a quick tour of the key features.",
    icon: <Sparkles className="w-8 h-8 text-primary" />,
    tip: "This tour takes about 2 minutes",
  },
  {
    id: "sandboxes",
    title: "Sandboxes",
    description: "Create isolated environments for your AI agents. Each sandbox is a secure container with configurable resources and isolation levels.",
    icon: <Box className="w-8 h-8 text-primary" />,
    tip: "Press ⌘+Shift+N to quickly create a new sandbox",
  },
  {
    id: "agents",
    title: "Agents",
    description: "Configure AI agents with different architectures: ReAct for step-by-step reasoning, Planner for goal decomposition, or Graph for complex workflows.",
    icon: <Zap className="w-8 h-8 text-primary" />,
    tip: "Choose Mistral Large for best reasoning capabilities",
  },
  {
    id: "runs",
    title: "Runs & Traces",
    description: "Monitor agent executions in real-time. View detailed traces of each step including observations, thoughts, and actions.",
    icon: <Play className="w-8 h-8 text-primary" />,
    tip: "Click on any run to see the full execution trace",
  },
  {
    id: "observability",
    title: "Observability",
    description: "Track metrics, analyze performance, and replay executions. Debug issues with step-by-step replay and state inspection.",
    icon: <Eye className="w-8 h-8 text-primary" />,
    tip: "Use the time range selector to focus on specific periods",
  },
  {
    id: "complete",
    title: "You're All Set!",
    description: "You're ready to start building with AI agents. Create your first sandbox to get started.",
    icon: <CheckCircle2 className="w-8 h-8 text-success" />,
  },
]

interface OnboardingProps {
  onComplete: () => void
  onSkip: () => void
}

export function Onboarding({ onComplete, onSkip }: OnboardingProps) {
  const [currentStep, setCurrentStep] = useState(0)
  const step = onboardingSteps[currentStep]
  const progress = ((currentStep + 1) / onboardingSteps.length) * 100

  const handleNext = () => {
    if (currentStep < onboardingSteps.length - 1) {
      setCurrentStep(currentStep + 1)
    } else {
      onComplete()
    }
  }

  const handleBack = () => {
    if (currentStep > 0) {
      setCurrentStep(currentStep - 1)
    }
  }

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="fixed inset-0 z-50 flex items-center justify-center bg-background/80 backdrop-blur-sm"
    >
      <motion.div
        initial={{ scale: 0.9, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        exit={{ scale: 0.9, opacity: 0 }}
        transition={{ type: "spring", damping: 20, stiffness: 300 }}
      >
        <Card className="w-full max-w-lg p-8 border-2 border-primary/20 shadow-2xl">
          {/* Header */}
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center gap-2">
              {onboardingSteps.map((_, i) => (
                <div
                  key={i}
                  className={`w-2 h-2 rounded-full transition-colors ${
                    i === currentStep
                      ? "bg-primary"
                      : i < currentStep
                        ? "bg-primary/50"
                        : "bg-muted"
                  }`}
                />
              ))}
            </div>
            <Button variant="ghost" size="icon" onClick={onSkip}>
              <X className="w-4 h-4" />
            </Button>
          </div>

          {/* Progress */}
          <Progress value={progress} className="h-1 mb-8" />

          {/* Content */}
          <AnimatePresence mode="wait">
            <motion.div
              key={step.id}
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -20 }}
              transition={{ duration: 0.2 }}
              className="text-center"
            >
              <motion.div
                initial={{ scale: 0.8 }}
                animate={{ scale: 1 }}
                transition={{ delay: 0.1, type: "spring", stiffness: 200 }}
                className="mx-auto w-20 h-20 bg-primary/10 rounded-2xl flex items-center justify-center mb-6"
              >
                {step.icon}
              </motion.div>

              <h2 className="text-2xl font-bold text-foreground mb-3">{step.title}</h2>
              <p className="text-muted-foreground mb-6 leading-relaxed">{step.description}</p>

              {step.tip && (
                <div className="bg-muted/50 rounded-lg p-3 mb-6">
                  <p className="text-xs text-muted-foreground">
                    <span className="font-medium">Tip:</span> {step.tip}
                  </p>
                </div>
              )}
            </motion.div>
          </AnimatePresence>

          {/* Navigation */}
          <div className="flex items-center justify-between pt-4">
            <Button
              variant="ghost"
              onClick={handleBack}
              disabled={currentStep === 0}
              className="gap-2"
            >
              <ChevronLeft className="w-4 h-4" />
              Back
            </Button>

            <Button onClick={handleNext} className="gap-2">
              {currentStep === onboardingSteps.length - 1 ? (
                "Get Started"
              ) : (
                <>
                  Next
                  <ChevronRight className="w-4 h-4" />
                </>
              )}
            </Button>
          </div>
        </Card>
      </motion.div>
    </motion.div>
  )
}

// ============ Onboarding Hook ============

const ONBOARDING_KEY = "sbaas_onboarding_completed"

export function useOnboarding() {
  const [showOnboarding, setShowOnboarding] = useState(false)
  const [isLoaded, setIsLoaded] = useState(false)

  useEffect(() => {
    const completed = localStorage.getItem(ONBOARDING_KEY)
    if (!completed) {
      setShowOnboarding(true)
    }
    setIsLoaded(true)
  }, [])

  const completeOnboarding = () => {
    localStorage.setItem(ONBOARDING_KEY, "true")
    setShowOnboarding(false)
  }

  const skipOnboarding = () => {
    localStorage.setItem(ONBOARDING_KEY, "skipped")
    setShowOnboarding(false)
  }

  const resetOnboarding = () => {
    localStorage.removeItem(ONBOARDING_KEY)
    setShowOnboarding(true)
  }

  return {
    showOnboarding: isLoaded && showOnboarding,
    completeOnboarding,
    skipOnboarding,
    resetOnboarding,
  }
}

// ============ Tooltip Tour ============

interface TooltipTourStep {
  target: string
  title: string
  description: string
  position?: "top" | "bottom" | "left" | "right"
}

interface TooltipTourProps {
  steps: TooltipTourStep[]
  onComplete: () => void
}

export function TooltipTour({ steps, onComplete }: TooltipTourProps) {
  const [currentStep, setCurrentStep] = useState(0)
  const step = steps[currentStep]

  const handleNext = () => {
    if (currentStep < steps.length - 1) {
      setCurrentStep(currentStep + 1)
    } else {
      onComplete()
    }
  }

  useEffect(() => {
    const target = document.querySelector(step.target)
    if (target) {
      target.scrollIntoView({ behavior: "smooth", block: "center" })
    }
  }, [step.target])

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="fixed z-50 p-4 bg-popover border border-border rounded-lg shadow-xl max-w-xs"
      style={{ /* Position would be calculated based on target */ }}
    >
      <p className="text-xs text-muted-foreground mb-1">
        Step {currentStep + 1} of {steps.length}
      </p>
      <h4 className="font-semibold text-foreground mb-2">{step.title}</h4>
      <p className="text-sm text-muted-foreground mb-4">{step.description}</p>
      <div className="flex justify-between">
        <Button variant="ghost" size="sm" onClick={onComplete}>
          Skip
        </Button>
        <Button size="sm" onClick={handleNext}>
          {currentStep === steps.length - 1 ? "Done" : "Next"}
        </Button>
      </div>
    </motion.div>
  )
}
