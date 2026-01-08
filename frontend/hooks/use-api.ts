/**
 * API Hooks
 * 
 * React hooks for data fetching with loading states,
 * error handling, and automatic refresh.
 */

import { useState, useEffect, useCallback } from "react"
import type { APIResponse, APIError } from "@/lib/api"

interface UseAPIState<T> {
  data: T | null
  error: APIError | null
  isLoading: boolean
  isError: boolean
}

interface UseAPIOptions {
  enabled?: boolean
  refetchInterval?: number
  onSuccess?: (data: unknown) => void
  onError?: (error: APIError) => void
}

export function useAPI<T>(
  fetcher: () => Promise<APIResponse<T>>,
  dependencies: unknown[] = [],
  options: UseAPIOptions = {}
): UseAPIState<T> & { refetch: () => Promise<void> } {
  const { enabled = true, refetchInterval, onSuccess, onError } = options
  
  const [state, setState] = useState<UseAPIState<T>>({
    data: null,
    error: null,
    isLoading: enabled,
    isError: false,
  })

  const fetchData = useCallback(async () => {
    if (!enabled) return
    
    setState((prev) => ({ ...prev, isLoading: true }))
    
    try {
      const response = await fetcher()
      
      if (response.ok && response.data) {
        setState({
          data: response.data,
          error: null,
          isLoading: false,
          isError: false,
        })
        onSuccess?.(response.data)
      } else {
        setState({
          data: null,
          error: response.error,
          isLoading: false,
          isError: true,
        })
        onError?.(response.error!)
      }
    } catch (err) {
      const error: APIError = {
        message: err instanceof Error ? err.message : "Unknown error",
        code: "FETCH_ERROR",
        status: 0,
      }
      setState({
        data: null,
        error,
        isLoading: false,
        isError: true,
      })
      onError?.(error)
    }
  }, [fetcher, enabled, onSuccess, onError])

  useEffect(() => {
    fetchData()
  }, [...dependencies, enabled])

  useEffect(() => {
    if (!refetchInterval || !enabled) return
    
    const interval = setInterval(fetchData, refetchInterval)
    return () => clearInterval(interval)
  }, [fetchData, refetchInterval, enabled])

  return {
    ...state,
    refetch: fetchData,
  }
}

export function useMutation<TData, TVariables>(
  mutationFn: (variables: TVariables) => Promise<APIResponse<TData>>
) {
  const [state, setState] = useState<{
    data: TData | null
    error: APIError | null
    isLoading: boolean
    isError: boolean
    isSuccess: boolean
  }>({
    data: null,
    error: null,
    isLoading: false,
    isError: false,
    isSuccess: false,
  })

  const mutate = useCallback(
    async (
      variables: TVariables,
      options?: {
        onSuccess?: (data: TData) => void
        onError?: (error: APIError) => void
      }
    ) => {
      setState((prev) => ({
        ...prev,
        isLoading: true,
        isError: false,
        isSuccess: false,
      }))

      try {
        const response = await mutationFn(variables)

        if (response.ok && response.data) {
          setState({
            data: response.data,
            error: null,
            isLoading: false,
            isError: false,
            isSuccess: true,
          })
          options?.onSuccess?.(response.data)
          return response
        } else {
          setState({
            data: null,
            error: response.error,
            isLoading: false,
            isError: true,
            isSuccess: false,
          })
          options?.onError?.(response.error!)
          return response
        }
      } catch (err) {
        const error: APIError = {
          message: err instanceof Error ? err.message : "Unknown error",
          code: "MUTATION_ERROR",
          status: 0,
        }
        setState({
          data: null,
          error,
          isLoading: false,
          isError: true,
          isSuccess: false,
        })
        options?.onError?.(error)
        return { data: null, error, ok: false }
      }
    },
    [mutationFn]
  )

  const reset = useCallback(() => {
    setState({
      data: null,
      error: null,
      isLoading: false,
      isError: false,
      isSuccess: false,
    })
  }, [])

  return {
    ...state,
    mutate,
    reset,
  }
}
