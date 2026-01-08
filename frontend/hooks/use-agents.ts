"use client"

import { useState, useEffect, useCallback } from "react"
import { createClient } from "@/lib/supabase/client"
import type { Database } from "@/lib/supabase/types"

type Agent = Database["public"]["Tables"]["agents"]["Row"]
type AgentInsert = Database["public"]["Tables"]["agents"]["Insert"]
type AgentUpdate = Database["public"]["Tables"]["agents"]["Update"]

interface UseAgentsReturn {
  agents: Agent[]
  loading: boolean
  error: string | null
  refetch: () => Promise<void>
  createAgent: (data: Omit<AgentInsert, "user_id">) => Promise<Agent>
  updateAgent: (id: string, data: AgentUpdate) => Promise<Agent>
  deleteAgent: (id: string) => Promise<void>
}

export function useAgents(): UseAgentsReturn {
  const [agents, setAgents] = useState<Agent[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const supabase = createClient()

  const fetchAgents = useCallback(async () => {
    setLoading(true)
    setError(null)

    try {
      const { data: { user } } = await supabase.auth.getUser()
      if (!user) {
        setAgents([])
        return
      }

      const { data, error: fetchError } = await supabase
        .from("agents")
        .select("*")
        .eq("user_id", user.id)
        .order("created_at", { ascending: false })

      if (fetchError) throw fetchError
      setAgents(data || [])
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to fetch agents")
    } finally {
      setLoading(false)
    }
  }, [supabase])

  useEffect(() => {
    fetchAgents()

    const channel = supabase
      .channel("agents_changes")
      .on(
        "postgres_changes",
        { event: "*", schema: "public", table: "agents" },
        () => {
          fetchAgents()
        }
      )
      .subscribe()

    return () => {
      supabase.removeChannel(channel)
    }
  }, [supabase, fetchAgents])

  const createAgent = useCallback(
    async (data: Omit<AgentInsert, "user_id">) => {
      const { data: { user } } = await supabase.auth.getUser()
      if (!user) throw new Error("Not authenticated")

      const { data: newAgent, error } = await supabase
        .from("agents")
        .insert({ ...data, user_id: user.id } as any)
        .select()
        .single()

      if (error) throw error
      return newAgent
    },
    [supabase]
  )

  const updateAgent = useCallback(
    async (id: string, data: AgentUpdate) => {
      const { data: updated, error } = await supabase
        .from("agents")
        // @ts-ignore - Supabase type inference issue
        .update(data)
        .eq("id", id)
        .select()
        .single()

      if (error) throw error
      return updated
    },
    [supabase]
  )

  const deleteAgent = useCallback(
    async (id: string) => {
      const { error } = await supabase.from("agents").delete().eq("id", id)
      if (error) throw error
    },
    [supabase]
  )

  return {
    agents,
    loading,
    error,
    refetch: fetchAgents,
    createAgent,
    updateAgent,
    deleteAgent,
  }
}
