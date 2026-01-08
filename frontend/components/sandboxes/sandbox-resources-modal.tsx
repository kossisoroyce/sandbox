"use client"

import { useState, useEffect } from "react"
import { X, Package, Database, Wrench, Code, Loader2, ExternalLink, RefreshCw } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"

interface SandboxResourcesModalProps {
  endpoint: string
  apiKey: string
  sandboxId: string
  sandboxType: string
  isOpen: boolean
  onClose: () => void
}

interface ResourceManifest {
  sandbox: {
    id: string
    type: string
    name: string
    status: string
    python: string
  }
  datasets: string[]
  tools: string[]
  helpers: string[]
  packages: Array<{ name: string; version: string }>
  endpoints: Record<string, string>
}

export function SandboxResourcesModal({
  endpoint,
  apiKey,
  sandboxId,
  sandboxType,
  isOpen,
  onClose,
}: SandboxResourcesModalProps) {
  const [resources, setResources] = useState<ResourceManifest | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const fetchResources = async () => {
    setLoading(true)
    setError(null)

    try {
      const response = await fetch(`${endpoint}/resources.json`)
      if (!response.ok) throw new Error("Failed to fetch resources")
      const data = await response.json()
      setResources(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load resources")
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (isOpen) {
      fetchResources()
    }
  }, [isOpen, endpoint])

  if (!isOpen) return null

  return (
    <div className="fixed inset-0 z-50 bg-black/80 flex items-center justify-center p-4">
      <div className="bg-zinc-900 border border-zinc-700 rounded-lg w-full max-w-3xl max-h-[80vh] flex flex-col shadow-2xl">
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-zinc-700">
          <div className="flex items-center gap-3">
            <Package className="w-5 h-5 text-blue-500" />
            <div>
              <h3 className="font-semibold text-white">Sandbox Resources</h3>
              <p className="text-xs text-zinc-400">
                {sandboxType} • {sandboxId.slice(0, 8)}...
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <Button
              variant="ghost"
              size="icon"
              onClick={fetchResources}
              disabled={loading}
              className="h-8 w-8 text-zinc-400 hover:text-white"
            >
              <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
            </Button>
            <Button
              variant="ghost"
              size="icon"
              onClick={onClose}
              className="h-8 w-8 text-zinc-400 hover:text-white"
            >
              <X className="w-4 h-4" />
            </Button>
          </div>
        </div>

        {/* Content */}
        <div className="flex-1 overflow-y-auto p-6">
          {loading && (
            <div className="flex items-center justify-center py-12">
              <Loader2 className="w-8 h-8 animate-spin text-zinc-500" />
            </div>
          )}

          {error && (
            <div className="bg-red-500/10 border border-red-500/20 rounded-lg p-4 text-red-400 text-sm">
              {error}
            </div>
          )}

          {resources && !loading && (
            <div className="space-y-6">
              {/* Sandbox Info */}
              <div className="bg-zinc-800/50 rounded-lg p-4">
                <div className="flex items-center gap-2 mb-3">
                  <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
                  <span className="text-sm font-medium text-white">{resources.sandbox.name}</span>
                  <Badge variant="outline" className="text-xs ml-auto">
                    {resources.sandbox.status}
                  </Badge>
                </div>
                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div>
                    <span className="text-zinc-500">ID:</span>
                    <span className="text-zinc-300 ml-2 font-mono text-xs">{resources.sandbox.id.slice(0, 12)}...</span>
                  </div>
                  <div>
                    <span className="text-zinc-500">Type:</span>
                    <span className="text-zinc-300 ml-2">{resources.sandbox.type}</span>
                  </div>
                  <div className="col-span-2">
                    <span className="text-zinc-500">Python:</span>
                    <span className="text-zinc-300 ml-2 font-mono text-xs">{resources.sandbox.python?.split(" ")[0]}</span>
                  </div>
                </div>
              </div>

              {/* Datasets */}
              <div>
                <div className="flex items-center gap-2 mb-3">
                  <Database className="w-4 h-4 text-purple-500" />
                  <h4 className="text-sm font-medium text-white">Datasets</h4>
                  <Badge variant="secondary" className="text-xs ml-auto">
                    {resources.datasets.length}
                  </Badge>
                </div>
                {resources.datasets.length > 0 ? (
                  <div className="grid grid-cols-2 gap-2">
                    {resources.datasets.map((dataset, i) => (
                      <div
                        key={i}
                        className="bg-zinc-800/50 rounded px-3 py-2 text-sm font-mono text-zinc-300"
                      >
                        {dataset}
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-sm text-zinc-500">No datasets configured</p>
                )}
              </div>

              {/* Tools */}
              <div>
                <div className="flex items-center gap-2 mb-3">
                  <Wrench className="w-4 h-4 text-amber-500" />
                  <h4 className="text-sm font-medium text-white">Tools</h4>
                  <Badge variant="secondary" className="text-xs ml-auto">
                    {resources.tools.length}
                  </Badge>
                </div>
                {resources.tools.length > 0 ? (
                  <div className="flex flex-wrap gap-2">
                    {resources.tools.map((tool, i) => (
                      <Badge key={i} variant="outline" className="text-blue-400 border-blue-500/30">
                        {tool}
                      </Badge>
                    ))}
                  </div>
                ) : (
                  <p className="text-sm text-zinc-500">No tools configured</p>
                )}
              </div>

              {/* Helpers */}
              <div>
                <div className="flex items-center gap-2 mb-3">
                  <Code className="w-4 h-4 text-green-500" />
                  <h4 className="text-sm font-medium text-white">Helper Functions</h4>
                  <Badge variant="secondary" className="text-xs ml-auto">
                    {resources.helpers.length}
                  </Badge>
                </div>
                {resources.helpers.length > 0 ? (
                  <div className="flex flex-wrap gap-2">
                    {resources.helpers.map((helper, i) => (
                      <code
                        key={i}
                        className="bg-zinc-800 text-green-400 px-2 py-1 rounded text-xs font-mono"
                      >
                        {helper}()
                      </code>
                    ))}
                  </div>
                ) : (
                  <p className="text-sm text-zinc-500">No helpers configured</p>
                )}
              </div>

              {/* Packages */}
              <div>
                <div className="flex items-center gap-2 mb-3">
                  <Package className="w-4 h-4 text-cyan-500" />
                  <h4 className="text-sm font-medium text-white">Installed Packages</h4>
                  <Badge variant="secondary" className="text-xs ml-auto">
                    {resources.packages.length}
                  </Badge>
                </div>
                <div className="bg-zinc-800/50 rounded-lg p-3 max-h-48 overflow-y-auto">
                  <div className="grid grid-cols-2 sm:grid-cols-3 gap-2 text-xs font-mono">
                    {resources.packages.slice(0, 30).map((pkg, i) => (
                      <div key={i} className="text-zinc-400">
                        <span className="text-zinc-300">{pkg.name}</span>
                        <span className="text-zinc-600 ml-1">{pkg.version}</span>
                      </div>
                    ))}
                    {resources.packages.length > 30 && (
                      <div className="text-zinc-500 col-span-full">
                        +{resources.packages.length - 30} more packages
                      </div>
                    )}
                  </div>
                </div>
              </div>

              {/* Endpoints */}
              <div>
                <div className="flex items-center gap-2 mb-3">
                  <ExternalLink className="w-4 h-4 text-rose-500" />
                  <h4 className="text-sm font-medium text-white">API Endpoints</h4>
                </div>
                <div className="bg-zinc-800/50 rounded-lg p-3">
                  <div className="space-y-1 text-sm font-mono">
                    {Object.entries(resources.endpoints).map(([name, path]) => (
                      <div key={name} className="flex items-center gap-2">
                        <span className="text-zinc-500 w-24">{name}:</span>
                        <span className="text-zinc-300">{endpoint}{path}</span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="border-t border-zinc-700 px-6 py-3 flex justify-between items-center">
          <a
            href={endpoint}
            target="_blank"
            rel="noopener noreferrer"
            className="text-sm text-blue-400 hover:text-blue-300 flex items-center gap-1"
          >
            Open Sandbox Dashboard
            <ExternalLink className="w-3 h-3" />
          </a>
          <Button variant="outline" onClick={onClose}>
            Close
          </Button>
        </div>
      </div>
    </div>
  )
}
