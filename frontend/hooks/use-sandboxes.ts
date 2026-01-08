"use client"

import { useState, useEffect, useCallback } from "react"
import { createClient } from "@/lib/supabase/client"
import type { Database } from "@/lib/supabase/types"

type Sandbox = Database["public"]["Tables"]["sandboxes"]["Row"]
type SandboxInsert = Database["public"]["Tables"]["sandboxes"]["Insert"]
type SandboxUpdate = Database["public"]["Tables"]["sandboxes"]["Update"]

interface UseSandboxesReturn {
  sandboxes: Sandbox[]
  loading: boolean
  error: string | null
  refetch: () => Promise<void>
  createSandbox: (data: Omit<SandboxInsert, "user_id">) => Promise<Sandbox>
  updateSandbox: (id: string, data: SandboxUpdate) => Promise<Sandbox>
  deleteSandbox: (id: string) => Promise<void>
  startSandbox: (id: string) => Promise<void>
  stopSandbox: (id: string) => Promise<void>
}

export function useSandboxes(): UseSandboxesReturn {
  const [sandboxes, setSandboxes] = useState<Sandbox[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const supabase = createClient()

  const fetchSandboxes = useCallback(async () => {
    setLoading(true)
    setError(null)

    try {
      const { data: { user } } = await supabase.auth.getUser()
      if (!user) {
        setSandboxes([])
        return
      }

      const { data, error: fetchError } = await supabase
        .from("sandboxes")
        .select("*")
        .eq("user_id", user.id)
        .order("created_at", { ascending: false })

      if (fetchError) throw fetchError
      setSandboxes(data || [])
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to fetch sandboxes")
    } finally {
      setLoading(false)
    }
  }, [supabase])

  useEffect(() => {
    fetchSandboxes()

    // Subscribe to realtime changes
    const channel = supabase
      .channel("sandboxes_changes")
      .on(
        "postgres_changes",
        { event: "*", schema: "public", table: "sandboxes" },
        () => {
          fetchSandboxes()
        }
      )
      .subscribe()

    return () => {
      supabase.removeChannel(channel)
    }
  }, [supabase, fetchSandboxes])

  const createSandbox = useCallback(
    async (data: Omit<SandboxInsert, "user_id">) => {
      const { data: { user } } = await supabase.auth.getUser()
      if (!user) throw new Error("Not authenticated")

      // First create the sandbox record in Supabase
      const { data: newSandbox, error } = await supabase
        .from("sandboxes")
        .insert({ ...data, user_id: user.id } as any)
        .select()
        .single()

      if (error) throw error
      
      const sandbox = newSandbox as Sandbox

      // Then provision the Docker container via sandbox API
      try {
        const response = await fetch("/api/sandboxes", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            sandbox_id: sandbox.id,
            name: sandbox.name,
            template: sandbox.template,
            cpu_limit: sandbox.cpu_limit,
            memory_limit: sandbox.memory_limit,
            disk_limit: sandbox.disk_limit,
            isolation_level: sandbox.isolation_level,
          }),
        })

        if (response.ok) {
          const containerData = await response.json()
          // Update sandbox with container info (try full update, fallback to status only)
          try {
            await supabase
              .from("sandboxes")
              // @ts-ignore
              .update({
                container_id: containerData.container_id,
                endpoint: containerData.endpoint,
                port: containerData.port,
                api_key: containerData.api_key?.slice(0, 12) + "...",
                status: "running",
              })
              .eq("id", sandbox.id)
          } catch {
            // Fallback: update only status if container columns don't exist
            await supabase
              .from("sandboxes")
              // @ts-ignore
              .update({ status: "running" })
              .eq("id", sandbox.id)
          }
        }
      } catch (err) {
        console.error("Failed to provision Docker container:", err)
        // Update status to failed if container provisioning fails
        await supabase
          .from("sandboxes")
          // @ts-ignore
          .update({ status: "failed" })
          .eq("id", sandbox.id)
      }

      return sandbox
    },
    [supabase]
  )

  const updateSandbox = useCallback(
    async (id: string, data: SandboxUpdate) => {
      const { data: updated, error } = await supabase
        .from("sandboxes")
        // @ts-ignore
        .update(data)
        .eq("id", id)
        .select()
        .single()

      if (error) throw error
      return updated
    },
    [supabase]
  )

  const deleteSandbox = useCallback(
    async (id: string) => {
      // First delete the Docker container
      try {
        await fetch(`/api/sandboxes/${id}`, { method: "DELETE" })
      } catch (err) {
        console.error("Failed to delete Docker container:", err)
      }
      
      // Then delete from Supabase
      const { error } = await supabase.from("sandboxes").delete().eq("id", id)
      if (error) throw error
    },
    [supabase]
  )

  const startSandbox = useCallback(
    async (id: string) => {
      // Call sandbox API to start container
      try {
        const response = await fetch(`/api/sandboxes/${id}/start`, { method: "POST" })
        if (response.ok) {
          await updateSandbox(id, { status: "running" })
        }
      } catch (err) {
        console.error("Failed to start sandbox:", err)
        throw err
      }
    },
    [updateSandbox]
  )

  const stopSandbox = useCallback(
    async (id: string) => {
      // Call sandbox API to stop container
      try {
        const response = await fetch(`/api/sandboxes/${id}/stop`, { method: "POST" })
        if (response.ok) {
          await updateSandbox(id, { status: "stopped" })
        }
      } catch (err) {
        console.error("Failed to stop sandbox:", err)
        throw err
      }
    },
    [updateSandbox]
  )

  return {
    sandboxes,
    loading,
    error,
    refetch: fetchSandboxes,
    createSandbox,
    updateSandbox,
    deleteSandbox,
    startSandbox,
    stopSandbox,
  }
}

export function useSandbox(id: string) {
  const [sandbox, setSandbox] = useState<Sandbox | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const supabase = createClient()

  useEffect(() => {
    const fetchSandbox = async () => {
      setLoading(true)
      setError(null)

      try {
        const { data, error: fetchError } = await supabase
          .from("sandboxes")
          .select("*")
          .eq("id", id)
          .single()

        if (fetchError) throw fetchError
        setSandbox(data)
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to fetch sandbox")
      } finally {
        setLoading(false)
      }
    }

    fetchSandbox()

    // Subscribe to realtime changes
    const channel = supabase
      .channel(`sandbox_${id}`)
      .on(
        "postgres_changes",
        { event: "*", schema: "public", table: "sandboxes", filter: `id=eq.${id}` },
        (payload) => {
          if (payload.eventType === "DELETE") {
            setSandbox(null)
          } else {
            setSandbox(payload.new as Sandbox)
          }
        }
      )
      .subscribe()

    return () => {
      supabase.removeChannel(channel)
    }
  }, [id, supabase])

  return { sandbox, loading, error }
}
