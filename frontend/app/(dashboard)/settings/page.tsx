"use client"

import { useState } from "react"
import { Copy, Eye, EyeOff, Plus, Trash2, Users, CreditCard, Shield } from "lucide-react"
import { Card } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Badge } from "@/components/ui/badge"
import { Textarea } from "@/components/ui/textarea"

interface ApiKey {
  id: string
  name: string
  key: string
  createdAt: string
  lastUsed: string
}

interface TeamMember {
  id: string
  name: string
  email: string
  role: "admin" | "developer" | "viewer"
  joinedAt: string
  status: "active" | "invited" | "inactive"
}

interface AuditLog {
  id: string
  action: string
  user: string
  timestamp: string
  details: string
  status: "success" | "warning" | "error"
}

const mockApiKeys: ApiKey[] = [
  {
    id: "1",
    name: "Production API Key",
    key: "sk_prod_****************************abc123",
    createdAt: "2024-12-01",
    lastUsed: "2 minutes ago",
  },
  {
    id: "2",
    name: "Development API Key",
    key: "sk_dev_****************************xyz789",
    createdAt: "2024-11-15",
    lastUsed: "1 hour ago",
  },
  {
    id: "3",
    name: "Testing API Key",
    key: "sk_test_***************************def456",
    createdAt: "2024-11-01",
    lastUsed: "3 days ago",
  },
]

const mockTeamMembers: TeamMember[] = [
  {
    id: "1",
    name: "Sarah Johnson",
    email: "sarah@company.com",
    role: "admin",
    joinedAt: "2024-01-15",
    status: "active",
  },
  {
    id: "2",
    name: "Michael Chen",
    email: "mchen@company.com",
    role: "developer",
    joinedAt: "2024-06-20",
    status: "active",
  },
  {
    id: "3",
    name: "Alex Rodriguez",
    email: "arodriguez@company.com",
    role: "developer",
    joinedAt: "2024-09-10",
    status: "active",
  },
  {
    id: "4",
    name: "Emma Wilson",
    email: "ewilson@company.com",
    role: "viewer",
    joinedAt: "2024-11-01",
    status: "invited",
  },
]

const mockAuditLogs: AuditLog[] = [
  {
    id: "1",
    action: "Sandbox Created",
    user: "Michael Chen",
    timestamp: "2024-12-31 14:23:15",
    details: "Production Banking Env created",
    status: "success",
  },
  {
    id: "2",
    action: "Agent Deployed",
    user: "Sarah Johnson",
    timestamp: "2024-12-31 13:45:22",
    details: "Fraud Detector v2.1 deployed to production",
    status: "success",
  },
  {
    id: "3",
    action: "API Key Rotated",
    user: "Sarah Johnson",
    timestamp: "2024-12-31 10:12:05",
    details: "Production API Key rotated",
    status: "success",
  },
  {
    id: "4",
    action: "Failed Login",
    user: "unknown",
    timestamp: "2024-12-30 23:34:12",
    details: "Failed authentication attempt",
    status: "error",
  },
  {
    id: "5",
    action: "Team Member Added",
    user: "Sarah Johnson",
    timestamp: "2024-12-30 15:20:30",
    details: "Emma Wilson invited as Viewer",
    status: "success",
  },
]

const roleColors = {
  admin: "bg-destructive/10 text-destructive border-destructive/20",
  developer: "bg-primary/10 text-primary border-primary/20",
  viewer: "bg-muted text-muted-foreground border-muted",
}

const statusColors = {
  success: "bg-success/10 text-success border-success/20",
  warning: "bg-warning/10 text-warning border-warning/20",
  error: "bg-destructive/10 text-destructive border-destructive/20",
}

export default function SettingsPage() {
  const [visibleKeys, setVisibleKeys] = useState<Set<string>>(new Set())

  const toggleKeyVisibility = (keyId: string) => {
    const newVisible = new Set(visibleKeys)
    if (newVisible.has(keyId)) {
      newVisible.delete(keyId)
    } else {
      newVisible.add(keyId)
    }
    setVisibleKeys(newVisible)
  }

  return (
    <div className="p-5 space-y-5">
      {/* Header */}
      <div>
        <h1 className="text-xl font-semibold text-foreground">Settings</h1>
        <p className="text-muted-foreground mt-1">Manage your workspace, team, and security settings.</p>
      </div>

      <Tabs defaultValue="general" className="space-y-6">
        <TabsList className="grid w-full max-w-2xl grid-cols-5">
          <TabsTrigger value="general">General</TabsTrigger>
          <TabsTrigger value="api">API Keys</TabsTrigger>
          <TabsTrigger value="team">Team</TabsTrigger>
          <TabsTrigger value="billing">Billing</TabsTrigger>
          <TabsTrigger value="security">Security</TabsTrigger>
        </TabsList>

        {/* General Tab */}
        <TabsContent value="general" className="space-y-6">
          <Card className="p-4 bg-card border-border">
            <h3 className="text-sm font-semibold text-foreground mb-4">Workspace Settings</h3>
            <div className="space-y-4">
              <div>
                <Label>Workspace Name</Label>
                <Input defaultValue="Enterprise AI Sandbox" className="mt-1" />
              </div>
              <div>
                <Label>Workspace Email</Label>
                <Input defaultValue="workspace@company.com" type="email" className="mt-1" />
              </div>
              <div>
                <Label>Description</Label>
                <Textarea
                  defaultValue="Our central platform for managing AI agent deployments across the organization."
                  className="mt-1"
                  rows={3}
                />
              </div>
              <div>
                <Button className="bg-primary hover:bg-primary/90">Save Changes</Button>
              </div>
            </div>
          </Card>

          <Card className="p-4 bg-destructive/5 border border-destructive/20">
            <h3 className="text-sm font-semibold text-destructive mb-2">Danger Zone</h3>
            <p className="text-sm text-foreground/80 mb-4">
              Delete your workspace and all associated data. This action cannot be undone.
            </p>
            <Button variant="destructive">Delete Workspace</Button>
          </Card>
        </TabsContent>

        {/* API Keys Tab */}
        <TabsContent value="api" className="space-y-6">
          <div className="flex justify-between items-center">
            <div>
              <h3 className="text-sm font-semibold text-foreground">API Keys</h3>
              <p className="text-sm text-muted-foreground mt-1">Manage API keys for programmatic access</p>
            </div>
            <Button className="bg-primary hover:bg-primary/90 gap-2">
              <Plus className="w-4 h-4" />
              Generate New Key
            </Button>
          </div>

          <Card className="border border-border bg-card overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-border bg-muted/50">
                    <th className="px-6 py-3 text-left text-xs font-semibold text-foreground">Name</th>
                    <th className="px-6 py-3 text-left text-xs font-semibold text-foreground">Key</th>
                    <th className="px-6 py-3 text-left text-xs font-semibold text-foreground">Created</th>
                    <th className="px-6 py-3 text-left text-xs font-semibold text-foreground">Last Used</th>
                    <th className="px-6 py-3 text-right text-xs font-semibold text-foreground">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {mockApiKeys.map((apiKey) => (
                    <tr key={apiKey.id} className="border-b border-border hover:bg-muted/30 transition-colors">
                      <td className="px-6 py-4 text-sm font-medium text-foreground">{apiKey.name}</td>
                      <td className="px-6 py-4">
                        <div className="flex items-center gap-2">
                          <code className="text-sm text-muted-foreground font-mono">
                            {visibleKeys.has(apiKey.id) ? apiKey.key : apiKey.key.replace(/./g, "*")}
                          </code>
                          <Button
                            variant="ghost"
                            size="icon"
                            className="w-8 h-8"
                            onClick={() => toggleKeyVisibility(apiKey.id)}
                          >
                            {visibleKeys.has(apiKey.id) ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                          </Button>
                          <Button variant="ghost" size="icon" className="w-8 h-8" title="Copy key">
                            <Copy className="w-4 h-4" />
                          </Button>
                        </div>
                      </td>
                      <td className="px-6 py-4 text-sm text-muted-foreground">{apiKey.createdAt}</td>
                      <td className="px-6 py-4 text-sm text-muted-foreground">{apiKey.lastUsed}</td>
                      <td className="px-6 py-4 text-right">
                        <Button variant="ghost" size="sm" className="text-destructive hover:text-destructive">
                          <Trash2 className="w-4 h-4" />
                        </Button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        </TabsContent>

        {/* Team Tab */}
        <TabsContent value="team" className="space-y-6">
          <div className="flex justify-between items-center">
            <div>
              <h3 className="text-sm font-semibold text-foreground flex items-center gap-2">
                <Users className="w-4 h-4" />
                Team Members
              </h3>
              <p className="text-sm text-muted-foreground mt-1">Manage team access and permissions</p>
            </div>
            <Button className="bg-primary hover:bg-primary/90 gap-2">
              <Plus className="w-4 h-4" />
              Invite Member
            </Button>
          </div>

          <Card className="border border-border bg-card overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-border bg-muted/50">
                    <th className="px-6 py-3 text-left text-xs font-semibold text-foreground">Name</th>
                    <th className="px-6 py-3 text-left text-xs font-semibold text-foreground">Email</th>
                    <th className="px-6 py-3 text-left text-xs font-semibold text-foreground">Role</th>
                    <th className="px-6 py-3 text-left text-xs font-semibold text-foreground">Status</th>
                    <th className="px-6 py-3 text-left text-xs font-semibold text-foreground">Joined</th>
                    <th className="px-6 py-3 text-right text-xs font-semibold text-foreground">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {mockTeamMembers.map((member) => (
                    <tr key={member.id} className="border-b border-border hover:bg-muted/30 transition-colors">
                      <td className="px-6 py-4 text-sm font-medium text-foreground">{member.name}</td>
                      <td className="px-6 py-4 text-sm text-muted-foreground">{member.email}</td>
                      <td className="px-6 py-4">
                        <Badge className={`${roleColors[member.role]} border capitalize`}>{member.role}</Badge>
                      </td>
                      <td className="px-6 py-4">
                        <Badge variant="outline" className="capitalize">
                          {member.status}
                        </Badge>
                      </td>
                      <td className="px-6 py-4 text-sm text-muted-foreground">{member.joinedAt}</td>
                      <td className="px-6 py-4 text-right">
                        <Button variant="ghost" size="sm">
                          Edit
                        </Button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        </TabsContent>

        {/* Billing Tab */}
        <TabsContent value="billing" className="space-y-6">
          <Card className="p-4 bg-card border-border">
            <div className="flex items-start justify-between mb-6">
              <div>
                <h3 className="text-sm font-semibold text-foreground flex items-center gap-2">
                  <CreditCard className="w-4 h-4" />
                  Billing Plan
                </h3>
                <p className="text-sm text-muted-foreground mt-1">Current plan: Enterprise</p>
              </div>
              <Badge className="bg-success/10 text-success border-success/20 border">Active</Badge>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6 p-4 bg-muted/50 rounded">
              <div>
                <p className="text-xs text-muted-foreground">Monthly Cost</p>
                <p className="text-xl font-semibold text-foreground mt-1">$2,499</p>
              </div>
              <div>
                <p className="text-xs text-muted-foreground">Billing Cycle</p>
                <p className="text-lg font-semibold text-foreground mt-1">Jan 15 - Feb 14</p>
              </div>
              <div>
                <p className="text-xs text-muted-foreground">Next Invoice</p>
                <p className="text-lg font-semibold text-foreground mt-1">Jan 15, 2025</p>
              </div>
            </div>

            <div className="flex gap-3">
              <Button variant="outline">View Invoice</Button>
              <Button className="bg-primary hover:bg-primary/90">Upgrade Plan</Button>
            </div>
          </Card>
        </TabsContent>

        {/* Security Tab */}
        <TabsContent value="security" className="space-y-6">
          {/* Audit Logs */}
          <div>
            <h3 className="text-sm font-semibold text-foreground flex items-center gap-2 mb-3">
              <Shield className="w-4 h-4" />
              Audit Log
            </h3>

            <Card className="border border-border bg-card overflow-hidden">
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b border-border bg-muted/50">
                      <th className="px-6 py-3 text-left text-xs font-semibold text-foreground">Action</th>
                      <th className="px-6 py-3 text-left text-xs font-semibold text-foreground">User</th>
                      <th className="px-6 py-3 text-left text-xs font-semibold text-foreground">Timestamp</th>
                      <th className="px-6 py-3 text-left text-xs font-semibold text-foreground">Details</th>
                      <th className="px-6 py-3 text-left text-xs font-semibold text-foreground">Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {mockAuditLogs.map((log) => (
                      <tr key={log.id} className="border-b border-border hover:bg-muted/30 transition-colors">
                        <td className="px-6 py-4 text-sm font-medium text-foreground">{log.action}</td>
                        <td className="px-6 py-4 text-sm text-muted-foreground">{log.user}</td>
                        <td className="px-6 py-4 text-sm text-muted-foreground">{log.timestamp}</td>
                        <td className="px-6 py-4 text-sm text-foreground max-w-xs truncate">{log.details}</td>
                        <td className="px-6 py-4">
                          <Badge className={`${statusColors[log.status]} border capitalize`}>{log.status}</Badge>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>
          </div>

          {/* Security Options */}
          <Card className="p-4 bg-card border-border">
            <h3 className="text-sm font-semibold text-foreground mb-3">Security Options</h3>
            <div className="space-y-4">
              <div className="flex items-center justify-between p-4 bg-muted/50 rounded border border-border">
                <div>
                  <p className="font-medium text-foreground">Two-Factor Authentication</p>
                  <p className="text-sm text-muted-foreground">Enhance your account security</p>
                </div>
                <Button variant="outline">Enable</Button>
              </div>
              <div className="flex items-center justify-between p-4 bg-muted/50 rounded border border-border">
                <div>
                  <p className="font-medium text-foreground">API Rate Limiting</p>
                  <p className="text-sm text-muted-foreground">10,000 requests per minute</p>
                </div>
                <Button variant="outline">Configure</Button>
              </div>
              <div className="flex items-center justify-between p-4 bg-muted/50 rounded border border-border">
                <div>
                  <p className="font-medium text-foreground">IP Whitelisting</p>
                  <p className="text-sm text-muted-foreground">Restrict access by IP address</p>
                </div>
                <Button variant="outline">Manage</Button>
              </div>
            </div>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  )
}
