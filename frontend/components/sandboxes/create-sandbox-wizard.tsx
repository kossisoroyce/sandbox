"use client"

import { useState } from "react"
import { ChevronRight, ChevronLeft, Landmark, HeartPulse, Scale, ShoppingCart, type LucideIcon, Loader2 } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
import { Card } from "@/components/ui/card"
import { Slider } from "@/components/ui/slider"
import { useSandboxes } from "@/hooks/use-sandboxes"
import { toast } from "sonner"

interface CreateSandboxWizardProps {
  onComplete: () => void
}

export function CreateSandboxWizard({ onComplete }: CreateSandboxWizardProps) {
  const { createSandbox } = useSandboxes()
  const [step, setStep] = useState(1)
  const [isSubmitting, setIsSubmitting] = useState(false)
  
  const [formData, setFormData] = useState({
    name: "",
    description: "",
    template: "banking",
    cpu: 1000, // millicores (1 vCPU)
    memory: 512, // MB
    disk: 10, // GB
    isolationLevel: "L3" as "L1" | "L2" | "L3" | "L4",
  })

  const templates: { id: string; label: string; icon: LucideIcon; description: string }[] = [
    { id: "banking", label: "Banking", icon: Landmark, description: "Fraud detection, transactions" },
    { id: "healthcare", label: "Healthcare", icon: HeartPulse, description: "Patient diagnostics" },
    { id: "legal", label: "Legal", icon: Scale, description: "Document analysis" },
    { id: "ecommerce", label: "E-commerce", icon: ShoppingCart, description: "Order management" },
  ]

  const isolationLevels = [
    { id: "L1", label: "L1", description: "Basic isolation" },
    { id: "L2", label: "L2", description: "Standard isolation" },
    { id: "L3", label: "L3", description: "Enhanced isolation" },
    { id: "L4", label: "L4", description: "Maximum isolation" },
  ]

  const handleNext = () => {
    if (step < 5) setStep(step + 1)
  }

  const handleBack = () => {
    if (step > 1) setStep(step - 1)
  }

  const handleCreate = async () => {
    if (!formData.name) {
      toast.error("Please enter a sandbox name")
      return
    }

    try {
      setIsSubmitting(true)
      await createSandbox({
        name: formData.name,
        description: formData.description,
        template: formData.template,
        cpu_limit: formData.cpu,
        memory_limit: formData.memory,
        disk_limit: formData.disk * 1024, // Convert GB to MB
        isolation_level: formData.isolationLevel,
        status: "creating"
      })
      toast.success("Sandbox created successfully")
      onComplete()
    } catch (error) {
      console.error("Failed to create sandbox:", error)
      toast.error("Failed to create sandbox")
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <div className="space-y-6">
      {/* Step 1: Name & Description */}
      {step === 1 && (
        <div className="space-y-4">
          <div>
            <Label>Sandbox Name</Label>
            <Input
              placeholder="e.g., Production Banking Environment"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              className="mt-1"
            />
          </div>
          <div>
            <Label>Description</Label>
            <Textarea
              placeholder="Describe the purpose of this sandbox..."
              value={formData.description}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              className="mt-1"
              rows={3}
            />
          </div>
        </div>
      )}

      {/* Step 2: Environment Template */}
      {step === 2 && (
        <div className="space-y-4">
          <p className="text-sm text-muted-foreground">Select an environment template</p>
          <div className="grid grid-cols-2 gap-3">
            {templates.map((template) => (
              <Card
                key={template.id}
                className={`p-4 cursor-pointer border-2 transition-all ${
                  formData.template === template.id
                    ? "border-primary bg-primary/5"
                    : "border-border hover:border-primary/50"
                }`}
                onClick={() => setFormData({ ...formData, template: template.id })}
              >
                <template.icon className="w-6 h-6 text-primary mb-2" />
                <p className="font-semibold text-foreground">{template.label}</p>
                <p className="text-xs text-muted-foreground mt-1">{template.description}</p>
              </Card>
            ))}
          </div>
        </div>
      )}

      {/* Step 3: Configure Resources */}
      {step === 3 && (
        <div className="space-y-6">
          <div>
            <div className="flex justify-between items-center mb-2">
              <Label>CPU (vCPU)</Label>
              <span className="text-sm font-semibold text-primary">{(formData.cpu / 1000).toFixed(1)} vCPU</span>
            </div>
            <Slider
              value={[formData.cpu]}
              onValueChange={(value) => setFormData({ ...formData, cpu: value[0] })}
              min={100}
              max={4000}
              step={100}
              className="w-full"
            />
            <p className="text-xs text-muted-foreground mt-1">Allocated CPU resources (1000m = 1 vCPU)</p>
          </div>

          <div>
            <div className="flex justify-between items-center mb-2">
              <Label>Memory (RAM)</Label>
              <span className="text-sm font-semibold text-primary">{formData.memory} MB</span>
            </div>
            <Slider
              value={[formData.memory]}
              onValueChange={(value) => setFormData({ ...formData, memory: value[0] })}
              min={128}
              max={8192}
              step={128}
              className="w-full"
            />
            <p className="text-xs text-muted-foreground mt-1">Allocated memory for the container</p>
          </div>

          <div>
            <div className="flex justify-between items-center mb-2">
              <Label>Storage</Label>
              <span className="text-sm font-semibold text-primary">{formData.disk} GB</span>
            </div>
            <Slider
              value={[formData.disk]}
              onValueChange={(value) => setFormData({ ...formData, disk: value[0] })}
              min={1}
              max={100}
              step={1}
              className="w-full"
            />
            <p className="text-xs text-muted-foreground mt-1">Persistent storage volume size</p>
          </div>
        </div>
      )}

      {/* Step 4: Set Isolation Level */}
      {step === 4 && (
        <div className="space-y-3">
          <p className="text-sm text-muted-foreground">Select isolation level for security</p>
          <div className="space-y-2">
            {isolationLevels.map((level) => (
              <Card
                key={level.id}
                className={`p-3 cursor-pointer border transition-all ${
                  formData.isolationLevel === level.id
                    ? "border-primary bg-primary/5"
                    : "border-border hover:border-primary/50"
                }`}
                onClick={() => setFormData({ ...formData, isolationLevel: level.id as any })}
              >
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-semibold text-foreground">{level.label}</p>
                    <p className="text-xs text-muted-foreground">{level.description}</p>
                  </div>
                  <div
                    className={`w-4 h-4 rounded-full border-2 ${
                      formData.isolationLevel === level.id ? "border-primary bg-primary" : "border-border"
                    }`}
                  />
                </div>
              </Card>
            ))}
          </div>
        </div>
      )}

      {/* Step 5: Review & Create */}
      {step === 5 && (
        <div className="space-y-4 bg-muted/50 p-4 rounded-lg">
          <div className="space-y-3">
            <div className="flex justify-between">
              <span className="text-muted-foreground">Name</span>
              <span className="font-medium text-foreground">{formData.name}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">Template</span>
              <span className="font-medium text-foreground capitalize">{formData.template}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">Resources</span>
              <span className="font-medium text-foreground">
                {(formData.cpu / 1000).toFixed(1)} vCPU, {formData.memory} MB RAM, {formData.disk} GB Storage
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">Isolation Level</span>
              <span className="font-medium text-foreground">{formData.isolationLevel}</span>
            </div>
          </div>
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
        <Button variant="outline" onClick={handleBack} disabled={step === 1 || isSubmitting} className="gap-2 bg-transparent">
          <ChevronLeft className="w-4 h-4" />
          Back
        </Button>

        {step < 5 ? (
          <Button className="bg-primary hover:bg-primary/90 gap-2" onClick={handleNext}>
            Next
            <ChevronRight className="w-4 h-4" />
          </Button>
        ) : (
          <Button 
            className="bg-zinc-900 text-zinc-50 hover:bg-zinc-900/90 dark:bg-zinc-50 dark:text-zinc-900 dark:hover:bg-zinc-50/90" 
            onClick={handleCreate}
            disabled={isSubmitting}
          >
            {isSubmitting && <Loader2 className="w-4 h-4 mr-2 animate-spin" />}
            Create Sandbox
          </Button>
        )}
      </div>
    </div>
  );
};

export default CreateSandboxWizard;
