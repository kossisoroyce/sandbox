"use client"

import { useState, useEffect, useCallback } from "react"
import { createClient } from "@/lib/supabase/client"
import type { Database } from "@/lib/supabase/types"

type Run = Database["public"]["Tables"]["runs"]["Row"]
type RunStep = Database["public"]["Tables"]["run_steps"]["Row"]

interface RunWithDetails extends Run {
  sandbox_name?: string
  agent_name?: string
  steps_data?: RunStep[]
}

interface UseRunsReturn {
  runs: RunWithDetails[]
  loading: boolean
  error: string | null
  refetch: () => Promise<void>
}

export function useRuns(filters?: { status?: string; sandboxId?: string; agentId?: string }): UseRunsReturn {
  const [runs, setRuns] = useState<RunWithDetails[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const supabase = createClient()

  const fetchRuns = useCallback(async () => {
    setLoading(true)
    setError(null)

    try {
      const { data: { user } } = await supabase.auth.getUser()
      if (!user) {
        setRuns([])
        return
      }

      let query = supabase
        .from("runs")
        .select("*")
        .eq("user_id", user.id)
        .order("created_at", { ascending: false })
        .limit(100)

      if (filters?.status && filters.status !== "all") {
        query = query.eq("status", filters.status)
      }
      if (filters?.sandboxId) {
        query = query.eq("sandbox_id", filters.sandboxId)
      }
      if (filters?.agentId) {
        query = query.eq("agent_id", filters.agentId)
      }

      const { data, error: fetchError } = await query

      if (fetchError) throw fetchError
      setRuns(data || [])
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to fetch runs")
    } finally {
      setLoading(false)
    }
  }, [supabase, filters?.status, filters?.sandboxId, filters?.agentId])

  useEffect(() => {
    fetchRuns()

    const channel = supabase
      .channel("runs_changes")
      .on(
        "postgres_changes",
        { event: "*", schema: "public", table: "runs" },
        () => {
          fetchRuns()
        }
      )
      .subscribe()

    return () => {
      supabase.removeChannel(channel)
    }
  }, [supabase, fetchRuns])

  return {
    runs,
    loading,
    error,
    refetch: fetchRuns,
  }
}

export function useRun(id: string) {
  const [run, setRun] = useState<RunWithDetails | null>(null)
  const [steps, setSteps] = useState<RunStep[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const supabase = createClient()

  useEffect(() => {
    const fetchRun = async () => {
      setLoading(true)
      setError(null)

      try {
        const { data: runData, error: runError } = await supabase
          .from("runs")
          .select("*")
          .eq("id", id)
          .single()

        if (runError) throw runError
        setRun(runData)

        const { data: stepsData, error: stepsError } = await supabase
          .from("run_steps")
          .select("*")
          .eq("run_id", id)
          .order("created_at", { ascending: true })

        if (stepsError) throw stepsError
        setSteps(stepsData || [])
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to fetch run")
      } finally {
        setLoading(false)
      }
    }

    fetchRun()

    // Subscribe to realtime changes for run steps
    const channel = supabase
      .channel(`run_${id}`)
      .on(
        "postgres_changes",
        { event: "*", schema: "public", table: "run_steps", filter: `run_id=eq.${id}` },
        (payload) => {
          if (payload.eventType === "INSERT") {
            setSteps((prev) => [...prev, payload.new as RunStep])
          } else if (payload.eventType === "UPDATE") {
            setSteps((prev) =>
              prev.map((s) => (s.id === payload.new.id ? (payload.new as RunStep) : s))
            )
          }
        }
      )
      .on(
        "postgres_changes",
        { event: "*", schema: "public", table: "runs", filter: `id=eq.${id}` },
        (payload) => {
          setRun(payload.new as RunWithDetails)
        }
      )
      .subscribe()

    return () => {
      supabase.removeChannel(channel)
    }
  }, [id, supabase])

  return { run, steps, loading, error }
}
