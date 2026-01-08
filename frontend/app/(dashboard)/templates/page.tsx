"use client"

import { useState } from "react"
import { 
  ChevronRight, 
  Zap, 
  Landmark,
  HeartPulse,
  Headphones,
  ShoppingCart,
  Scale,
  Settings,
  Users,
  TrendingUp,
  type LucideIcon
} from "lucide-react"
import { Card } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog"

interface Template {
  id: string
  name: string
  icon: LucideIcon
  description: string
  actions: string[]
  difficulty: "beginner" | "intermediate" | "advanced"
  category: string
}

const templates: Template[] = [
  {
    id: "banking",
    name: "Banking Operations",
    icon: Landmark,
    description: "Fraud detection, transaction analysis, and risk assessment",
    actions: ["Fraud detection", "Transaction validation", "Risk scoring", "Alert generation", "Compliance checking"],
    difficulty: "advanced",
    category: "Finance",
  },
  {
    id: "healthcare",
    name: "Healthcare",
    icon: HeartPulse,
    description: "Patient diagnostics, treatment planning, and medical record analysis",
    actions: [
      "Symptom analysis",
      "Diagnosis assistance",
      "Treatment planning",
      "Drug interaction checking",
      "Patient monitoring",
    ],
    difficulty: "advanced",
    category: "Healthcare",
  },
  {
    id: "support",
    name: "Customer Support",
    icon: Headphones,
    description: "Ticket resolution, customer communication, and issue tracking",
    actions: ["Ticket routing", "Response generation", "Issue escalation", "Customer sentiment analysis", "KB search"],
    difficulty: "intermediate",
    category: "Customer Service",
  },
  {
    id: "ecommerce",
    name: "E-commerce",
    icon: ShoppingCart,
    description: "Order management, inventory tracking, and customer recommendations",
    actions: ["Order processing", "Inventory management", "Recommendations", "Returns handling", "Payment processing"],
    difficulty: "intermediate",
    category: "Retail",
  },
  {
    id: "legal",
    name: "Legal Contracts",
    icon: Scale,
    description: "Document analysis, contract review, and compliance checking",
    actions: ["Contract parsing", "Risk detection", "Clause extraction", "Compliance checking", "Template generation"],
    difficulty: "advanced",
    category: "Legal",
  },
  {
    id: "devops",
    name: "DevOps",
    icon: Settings,
    description: "Infrastructure management, log analysis, and incident response",
    actions: [
      "Log analysis",
      "Anomaly detection",
      "Incident alerting",
      "Deployment monitoring",
      "Performance optimization",
    ],
    difficulty: "advanced",
    category: "Infrastructure",
  },
  {
    id: "recruitment",
    name: "HR Recruitment",
    icon: Users,
    description: "Candidate screening, resume analysis, and interview assistance",
    actions: ["Resume screening", "Skill matching", "Interview analysis", "Feedback generation", "Offer optimization"],
    difficulty: "intermediate",
    category: "HR",
  },
  {
    id: "trading",
    name: "Financial Trading",
    icon: TrendingUp,
    description: "Market analysis, trading signals, and portfolio management",
    actions: ["Market analysis", "Signal generation", "Risk assessment", "Portfolio optimization", "Trend prediction"],
    difficulty: "advanced",
    category: "Finance",
  },
]

const difficultyColors = {
  beginner: "bg-muted text-muted-foreground border-border",
  intermediate: "bg-muted text-foreground border-border",
  advanced: "bg-accent text-foreground border-border",
}

export default function TemplatesPage() {
  const [selectedTemplate, setSelectedTemplate] = useState<Template | null>(null)
  const [openDialog, setOpenDialog] = useState(false)

  const handleSelectTemplate = (template: Template) => {
    setSelectedTemplate(template)
    setOpenDialog(true)
  }

  return (
    <div className="p-5 space-y-4">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-xl font-semibold text-foreground">Environment Templates</h1>
          <p className="text-muted-foreground mt-1">
            Pre-configured sandbox environments for different use cases and industries.
          </p>
        </div>
      </div>

      {/* Templates Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {templates.map((template) => (
          <Card
            key={template.id}
            className="border border-border bg-card hover:border-muted-foreground/50 transition-all overflow-hidden group cursor-pointer"
            onClick={() => handleSelectTemplate(template)}
          >
            <div className="p-4 space-y-3">
              {/* Icon and Title */}
              <div className="flex items-start justify-between">
                <div>
                  <template.icon className="w-6 h-6 text-muted-foreground mb-2" />
                  <h3 className="text-base font-bold text-foreground">{template.name}</h3>
                  <p className="text-sm text-muted-foreground mt-1">{template.category}</p>
                </div>
              </div>

              {/* Description */}
              <p className="text-sm text-foreground/80">{template.description}</p>

              {/* Actions List */}
              <div className="space-y-2">
                <p className="text-xs font-semibold text-muted-foreground uppercase">Available Actions</p>
                <div className="space-y-1">
                  {template.actions.slice(0, 3).map((action, i) => (
                    <div key={i} className="flex items-center gap-2 text-xs text-foreground">
                      <Zap className="w-3 h-3 text-muted-foreground flex-shrink-0" />
                      <span>{action}</span>
                    </div>
                  ))}
                  {template.actions.length > 3 && (
                    <p className="text-xs text-muted-foreground pl-5">+{template.actions.length - 3} more</p>
                  )}
                </div>
              </div>

              {/* Footer */}
              <div className="pt-4 border-t border-border flex items-center justify-between">
                <Badge className={`${difficultyColors[template.difficulty]} border capitalize text-xs`}>
                  {template.difficulty}
                </Badge>
                <Button variant="ghost" size="sm" className="gap-1 group-hover:translate-x-1 transition-transform">
                  Use Template
                  <ChevronRight className="w-4 h-4" />
                </Button>
              </div>
            </div>
          </Card>
        ))}
      </div>

      {/* Template Detail Dialog */}
      {selectedTemplate && (
        <Dialog open={openDialog} onOpenChange={setOpenDialog}>
          <DialogContent className="max-w-2xl">
            <DialogHeader>
              <div className="flex items-start gap-4">
                <selectedTemplate.icon className="w-10 h-10 text-muted-foreground" />
                <div>
                  <DialogTitle>{selectedTemplate.name}</DialogTitle>
                  <p className="text-sm text-muted-foreground mt-1">{selectedTemplate.category}</p>
                </div>
              </div>
            </DialogHeader>

            <div className="space-y-6 py-4">
              <div>
                <h4 className="font-semibold text-foreground mb-2">Description</h4>
                <p className="text-sm text-foreground/80">{selectedTemplate.description}</p>
              </div>

              <div>
                <h4 className="font-semibold text-foreground mb-3">Available Actions</h4>
                <div className="grid grid-cols-2 gap-2">
                  {selectedTemplate.actions.map((action, i) => (
                    <div key={i} className="flex items-center gap-2 p-2 bg-muted/50 rounded">
                      <Zap className="w-4 h-4 text-muted-foreground flex-shrink-0" />
                      <span className="text-sm text-foreground">{action}</span>
                    </div>
                  ))}
                </div>
              </div>

              <div>
                <h4 className="font-semibold text-foreground mb-2">Difficulty Level</h4>
                <Badge className={`${difficultyColors[selectedTemplate.difficulty]} border capitalize`}>
                  {selectedTemplate.difficulty}
                </Badge>
              </div>

              <div>
                <h4 className="font-semibold text-foreground mb-2">Sample Scenario</h4>
                <div className="p-4 bg-muted/30 rounded border border-border text-sm text-foreground/80">
                  {selectedTemplate.id === "banking" &&
                    "Agent analyzes incoming transactions, calculates fraud risk score, and automatically alerts security team if suspicious patterns detected."}
                  {selectedTemplate.id === "healthcare" &&
                    "Agent collects patient symptoms, searches medical database, suggests potential diagnoses, and recommends treatment options for physician review."}
                  {selectedTemplate.id === "support" &&
                    "Agent receives customer support tickets, analyzes sentiment, provides immediate response suggestions, and escalates complex issues to human agents."}
                  {selectedTemplate.id === "ecommerce" &&
                    "Agent processes customer orders, checks inventory, generates personalized product recommendations, and handles returns automatically."}
                  {selectedTemplate.id === "legal" &&
                    "Agent parses contract documents, identifies key clauses, detects potential legal risks, and checks compliance with company policies."}
                  {selectedTemplate.id === "devops" &&
                    "Agent monitors system logs, detects anomalies, generates alerts, and suggests remediation steps for infrastructure issues."}
                  {selectedTemplate.id === "recruitment" &&
                    "Agent screens resumes, matches candidates to job requirements, generates interview feedback, and assists with offer negotiations."}
                  {selectedTemplate.id === "trading" &&
                    "Agent analyzes market data, generates trading signals, calculates portfolio risk, and suggests rebalancing strategies."}
                </div>
              </div>

              <div className="flex gap-3 pt-4">
                <Button variant="outline" onClick={() => setOpenDialog(false)}>
                  Close
                </Button>
                <Button className="bg-primary hover:bg-primary/90 gap-2">
                  <Zap className="w-4 h-4" />
                  Use This Template
                </Button>
              </div>
            </div>
          </DialogContent>
        </Dialog>
      )}
    </div>
  )
}
