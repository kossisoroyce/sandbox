export type Json =
  | string
  | number
  | boolean
  | null
  | { [key: string]: Json | undefined }
  | Json[]

export interface Database {
  public: {
    Tables: {
      sandboxes: {
        Row: {
          id: string
          name: string
          description: string | null
          status: "running" | "stopped" | "failed" | "creating"
          template: string
          isolation_level: "L1" | "L2" | "L3" | "L4"
          cpu_limit: number
          memory_limit: number
          disk_limit: number
          container_id: string | null
          endpoint: string | null
          port: number
          api_key: string | null
          api_key_hash: string | null
          user_id: string
          created_at: string
          updated_at: string
        }
        Insert: {
          id?: string
          name: string
          description?: string | null
          status?: "running" | "stopped" | "failed" | "creating"
          template: string
          isolation_level?: "L1" | "L2" | "L3" | "L4"
          cpu_limit?: number
          memory_limit?: number
          disk_limit?: number
          container_id?: string | null
          endpoint?: string | null
          port?: number
          api_key?: string | null
          api_key_hash?: string | null
          user_id: string
          created_at?: string
          updated_at?: string
        }
        Update: {
          id?: string
          name?: string
          description?: string | null
          status?: "running" | "stopped" | "failed" | "creating"
          template?: string
          isolation_level?: "L1" | "L2" | "L3" | "L4"
          cpu_limit?: number
          memory_limit?: number
          disk_limit?: number
          container_id?: string | null
          endpoint?: string | null
          port?: number
          api_key?: string | null
          api_key_hash?: string | null
          user_id?: string
          created_at?: string
          updated_at?: string
        }
      }
      agents: {
        Row: {
          id: string
          name: string
          description: string | null
          type: "react" | "planner" | "graph"
          model: string
          tools: string[]
          system_prompt: string | null
          user_id: string
          created_at: string
          updated_at: string
        }
        Insert: {
          id?: string
          name: string
          description?: string | null
          type?: "react" | "planner" | "graph"
          model: string
          tools?: string[]
          system_prompt?: string | null
          user_id: string
          created_at?: string
          updated_at?: string
        }
        Update: {
          id?: string
          name?: string
          description?: string | null
          type?: "react" | "planner" | "graph"
          model?: string
          tools?: string[]
          system_prompt?: string | null
          user_id?: string
          created_at?: string
          updated_at?: string
        }
      }
      runs: {
        Row: {
          id: string
          sandbox_id: string
          agent_id: string
          status: "pending" | "running" | "completed" | "failed"
          steps: number
          duration_ms: number | null
          tokens_used: number | null
          input: Json | null
          output: Json | null
          error: string | null
          user_id: string
          created_at: string
          completed_at: string | null
        }
        Insert: {
          id?: string
          sandbox_id: string
          agent_id: string
          status?: "pending" | "running" | "completed" | "failed"
          steps?: number
          duration_ms?: number | null
          tokens_used?: number | null
          input?: Json | null
          output?: Json | null
          error?: string | null
          user_id: string
          created_at?: string
          completed_at?: string | null
        }
        Update: {
          id?: string
          sandbox_id?: string
          agent_id?: string
          status?: "pending" | "running" | "completed" | "failed"
          steps?: number
          duration_ms?: number | null
          tokens_used?: number | null
          input?: Json | null
          output?: Json | null
          error?: string | null
          user_id?: string
          created_at?: string
          completed_at?: string | null
        }
      }
      run_steps: {
        Row: {
          id: string
          run_id: string
          phase: "observe" | "think" | "plan" | "act" | "reflect"
          status: "pending" | "running" | "success" | "failed"
          duration_ms: number | null
          tokens_used: number | null
          input: Json | null
          output: Json | null
          error: string | null
          created_at: string
        }
        Insert: {
          id?: string
          run_id: string
          phase: "observe" | "think" | "plan" | "act" | "reflect"
          status?: "pending" | "running" | "success" | "failed"
          duration_ms?: number | null
          tokens_used?: number | null
          input?: Json | null
          output?: Json | null
          error?: string | null
          created_at?: string
        }
        Update: {
          id?: string
          run_id?: string
          phase?: "observe" | "think" | "plan" | "act" | "reflect"
          status?: "pending" | "running" | "success" | "failed"
          duration_ms?: number | null
          tokens_used?: number | null
          input?: Json | null
          output?: Json | null
          error?: string | null
          created_at?: string
        }
      }
      api_keys: {
        Row: {
          id: string
          name: string
          key_hash: string
          key_preview: string
          permissions: string[]
          last_used_at: string | null
          expires_at: string | null
          user_id: string
          created_at: string
        }
        Insert: {
          id?: string
          name: string
          key_hash: string
          key_preview: string
          permissions?: string[]
          last_used_at?: string | null
          expires_at?: string | null
          user_id: string
          created_at?: string
        }
        Update: {
          id?: string
          name?: string
          key_hash?: string
          key_preview?: string
          permissions?: string[]
          last_used_at?: string | null
          expires_at?: string | null
          user_id?: string
          created_at?: string
        }
      }
      user_profiles: {
        Row: {
          id: string
          email: string
          full_name: string | null
          avatar_url: string | null
          role: "admin" | "developer" | "viewer"
          created_at: string
          updated_at: string
        }
        Insert: {
          id: string
          email: string
          full_name?: string | null
          avatar_url?: string | null
          role?: "admin" | "developer" | "viewer"
          created_at?: string
          updated_at?: string
        }
        Update: {
          id?: string
          email?: string
          full_name?: string | null
          avatar_url?: string | null
          role?: "admin" | "developer" | "viewer"
          created_at?: string
          updated_at?: string
        }
      }
    }
    Views: {
      [_ in never]: never
    }
    Functions: {
      [_ in never]: never
    }
    Enums: {
      [_ in never]: never
    }
  }
}
