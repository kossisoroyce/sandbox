"use client"

import { useState } from "react"
import { ChevronRight, ChevronLeft } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
import { Card } from "@/components/ui/card"
import { Slider } from "@/components/ui/slider"

interface CreateAgentWizardProps {
  onComplete: () => void
}

export function CreateAgentWizard({ onComplete }: CreateAgentWizardProps) {
  const [step, setStep] = useState(1)
  const [formData, setFormData] = useState({
    name: "",
    architecture: "react",
    model: "gpt4",
    systemPrompt: "",
    tools: [] as string[],
    memory: 50,
  })

  const architectures = [
    { id: "react", label: "ReAct", description: "Reasoning + Acting with thought chains" },
    { id: "planner", label: "Planner", description: "Planning-based agent with step-by-step execution" },
    { id: "graph", label: "Graph", description: "Graph-based multi-agent orchestration" },
  ]

  const models = [
    { id: "gpt4", label: "GPT-4", provider: "OpenAI" },
    { id: "claude", label: "Claude 3", provider: "Anthropic" },
    { id: "mistral", label: "Mistral Large", provider: "Mistral" },
  ]

  const availableTools = [
    "transaction-analyzer",
    "risk-scorer",
    "alert-system",
    "medical-db",
    "symptom-matcher",
    "treatment-planner",
    "knowledge-base",
    "ticket-creator",
    "email-sender",
    "contract-parser",
    "risk-detector",
    "compliance-checker",
  ]

  const toggleTool = (tool: string) => {
    setFormData({
      ...formData,
      tools: formData.tools.includes(tool) ? formData.tools.filter((t) => t !== tool) : [...formData.tools, tool],
    })
  }

  const handleNext = () => {
    if (step < 5) setStep(step + 1)
  }

  const handleBack = () => {
    if (step > 1) setStep(step - 1)
  }

  const handleCreate = () => {
    console.log("Creating agent:", formData)
    onComplete()
  }

  return (
    <div className="space-y-6">
      {/* Step 1: Agent Name */}
      {step === 1 && (
        <div className="space-y-4">
          <div>
            <Label>Agent Name</Label>
            <Input
              placeholder="e.g., Banking Fraud Detector"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              className="mt-1"
            />
          </div>
        </div>
      )}

      {/* Step 2: Architecture */}
      {step === 2 && (
        <div className="space-y-4">
          <p className="text-sm text-muted-foreground">Select agent architecture</p>
          <div className="space-y-2">
            {architectures.map((arch) => (
              <Card
                key={arch.id}
                className={`p-4 cursor-pointer border-2 transition-all ${
                  formData.architecture === arch.id
                    ? "border-primary bg-primary/5"
                    : "border-border hover:border-primary/50"
                }`}
                onClick={() => setFormData({ ...formData, architecture: arch.id })}
              >
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-semibold text-foreground">{arch.label}</p>
                    <p className="text-xs text-muted-foreground mt-1">{arch.description}</p>
                  </div>
                  <div
                    className={`w-4 h-4 rounded-full border-2 ${
                      formData.architecture === arch.id ? "border-primary bg-primary" : "border-border"
                    }`}
                  />
                </div>
              </Card>
            ))}
          </div>
        </div>
      )}

      {/* Step 3: Model Selection */}
      {step === 3 && (
        <div className="space-y-4">
          <p className="text-sm text-muted-foreground">Select language model</p>
          <div className="grid grid-cols-3 gap-3">
            {models.map((model) => (
              <Card
                key={model.id}
                className={`p-4 cursor-pointer border-2 transition-all text-center ${
                  formData.model === model.id ? "border-primary bg-primary/5" : "border-border hover:border-primary/50"
                }`}
                onClick={() => setFormData({ ...formData, model: model.id })}
              >
                <p className="font-semibold text-foreground">{model.label}</p>
                <p className="text-xs text-muted-foreground mt-1">{model.provider}</p>
              </Card>
            ))}
          </div>
        </div>
      )}

      {/* Step 4: System Prompt */}
      {step === 4 && (
        <div className="space-y-4">
          <div>
            <Label>System Prompt</Label>
            <Textarea
              placeholder="Write the system prompt that defines agent behavior..."
              value={formData.systemPrompt}
              onChange={(e) => setFormData({ ...formData, systemPrompt: e.target.value })}
              className="mt-1 font-mono text-sm"
              rows={6}
            />
            <p className="text-xs text-muted-foreground mt-2">
              This prompt defines the agent's personality, capabilities, and constraints.
            </p>
          </div>

          <div>
            <div className="flex justify-between items-center mb-2">
              <Label>Memory Limit</Label>
              <span className="text-sm font-semibold text-primary">{formData.memory}%</span>
            </div>
            <Slider
              value={[formData.memory]}
              onValueChange={(value) => setFormData({ ...formData, memory: value[0] })}
              min={10}
              max={100}
              step={10}
              className="w-full"
            />
          </div>
        </div>
      )}

      {/* Step 5: Tool Selection */}
      {step === 5 && (
        <div className="space-y-4">
          <p className="text-sm text-muted-foreground">Select tools this agent can use</p>
          <div className="grid grid-cols-2 gap-3 max-h-96 overflow-y-auto">
            {availableTools.map((tool) => (
              <Card
                key={tool}
                className={`p-3 cursor-pointer border-2 transition-all ${
                  formData.tools.includes(tool)
                    ? "border-primary bg-primary/5"
                    : "border-border hover:border-primary/50"
                }`}
                onClick={() => toggleTool(tool)}
              >
                <div className="flex items-center justify-between">
                  <p className="text-sm font-medium text-foreground">{tool}</p>
                  <div
                    className={`w-4 h-4 rounded border-2 flex items-center justify-center ${
                      formData.tools.includes(tool) ? "border-primary bg-primary" : "border-border"
                    }`}
                  >
                    {formData.tools.includes(tool) && <div className="text-xs text-white">✓</div>}
                  </div>
                </div>
              </Card>
            ))}
          </div>
          <p className="text-xs text-muted-foreground">Selected: {formData.tools.length} tools</p>
        </div>
      )}

      {/* Step Counter */}
      <div className="flex items-center justify-between text-sm text-muted-foreground">
        <span>Step {step} of 5</span>
        <div className="flex gap-1">
          {Array.from({ length: 5 }).map((_, i) => (
            <div
              key={i}
              className={`h-1.5 rounded-full transition-all ${i < step ? "bg-primary w-8" : "bg-border w-2"}`}
            />
          ))}
        </div>
      </div>

      {/* Navigation */}
      <div className="flex gap-3 justify-between">
        <Button variant="outline" onClick={handleBack} disabled={step === 1} className="gap-2 bg-transparent">
          <ChevronLeft className="w-4 h-4" />
          Back
        </Button>

        {step < 5 ? (
          <Button className="bg-primary hover:bg-primary/90 gap-2" onClick={handleNext}>
            Next
            <ChevronRight className="w-4 h-4" />
          </Button>
        ) : (
          <Button className="bg-primary hover:bg-primary/90" onClick={handleCreate}>
            Create Agent
          </Button>
        )}
      </div>
    </div>
  )
}
