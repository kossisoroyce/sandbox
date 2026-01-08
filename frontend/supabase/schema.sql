-- Enable UUID extension
create extension if not exists "uuid-ossp";

-- Create Enums
create type user_role as enum ('admin', 'developer', 'viewer');
create type sandbox_status as enum ('running', 'stopped', 'failed', 'creating');
create type isolation_level as enum ('L1', 'L2', 'L3', 'L4');
create type agent_type as enum ('react', 'planner', 'graph');
create type run_status as enum ('pending', 'running', 'completed', 'failed');
create type step_phase as enum ('observe', 'think', 'plan', 'act', 'reflect');
create type step_status as enum ('pending', 'running', 'success', 'failed');

-- User Profiles Table (extends auth.users)
create table public.user_profiles (
  id uuid references auth.users on delete cascade not null primary key,
  email text not null,
  full_name text,
  avatar_url text,
  role user_role default 'viewer'::user_role,
  created_at timestamptz default now() not null,
  updated_at timestamptz default now() not null
);

-- RLS for user_profiles
alter table public.user_profiles enable row level security;
create policy "Users can view own profile" on public.user_profiles
  for select using (auth.uid() = id);
create policy "Users can update own profile" on public.user_profiles
  for update using (auth.uid() = id);

-- Function to handle new user signup
create or replace function public.handle_new_user()
returns trigger as $$
begin
  insert into public.user_profiles (id, email, full_name, avatar_url)
  values (new.id, new.email, new.raw_user_meta_data->>'full_name', new.raw_user_meta_data->>'avatar_url');
  return new;
end;
$$ language plpgsql security definer;

-- Trigger for new user signup
create trigger on_auth_user_created
  after insert on auth.users
  for each row execute procedure public.handle_new_user();

-- Sandboxes Table
create table public.sandboxes (
  id uuid default uuid_generate_v4() primary key,
  name text not null,
  description text,
  status sandbox_status default 'creating'::sandbox_status not null,
  template text not null,
  isolation_level isolation_level default 'L1'::isolation_level,
  cpu_limit int default 1000,
  memory_limit int default 512,
  disk_limit int default 10,
  container_id text,
  endpoint text,
  port int default 8443,
  api_key text,
  api_key_hash text,
  user_id uuid references auth.users not null,
  created_at timestamptz default now() not null,
  updated_at timestamptz default now() not null
);

-- RLS for sandboxes
alter table public.sandboxes enable row level security;
create policy "Users can view own sandboxes" on public.sandboxes
  for select using (auth.uid() = user_id);
create policy "Users can insert own sandboxes" on public.sandboxes
  for insert with check (auth.uid() = user_id);
create policy "Users can update own sandboxes" on public.sandboxes
  for update using (auth.uid() = user_id);
create policy "Users can delete own sandboxes" on public.sandboxes
  for delete using (auth.uid() = user_id);

-- Agents Table
create table public.agents (
  id uuid default uuid_generate_v4() primary key,
  name text not null,
  description text,
  type agent_type default 'react'::agent_type not null,
  model text not null,
  tools text[] default array[]::text[],
  system_prompt text,
  user_id uuid references auth.users not null,
  created_at timestamptz default now() not null,
  updated_at timestamptz default now() not null
);

-- RLS for agents
alter table public.agents enable row level security;
create policy "Users can view own agents" on public.agents
  for select using (auth.uid() = user_id);
create policy "Users can insert own agents" on public.agents
  for insert with check (auth.uid() = user_id);
create policy "Users can update own agents" on public.agents
  for update using (auth.uid() = user_id);
create policy "Users can delete own agents" on public.agents
  for delete using (auth.uid() = user_id);

-- Runs Table
create table public.runs (
  id uuid default uuid_generate_v4() primary key,
  sandbox_id uuid references public.sandboxes on delete cascade not null,
  agent_id uuid references public.agents on delete cascade not null,
  status run_status default 'pending'::run_status not null,
  steps int default 0,
  duration_ms int,
  tokens_used int,
  input jsonb,
  output jsonb,
  error text,
  user_id uuid references auth.users not null,
  created_at timestamptz default now() not null,
  completed_at timestamptz
);

-- RLS for runs
alter table public.runs enable row level security;
create policy "Users can view own runs" on public.runs
  for select using (auth.uid() = user_id);
create policy "Users can insert own runs" on public.runs
  for insert with check (auth.uid() = user_id);
create policy "Users can update own runs" on public.runs
  for update using (auth.uid() = user_id);

-- Run Steps Table
create table public.run_steps (
  id uuid default uuid_generate_v4() primary key,
  run_id uuid references public.runs on delete cascade not null,
  phase step_phase not null,
  status step_status default 'pending'::step_status not null,
  duration_ms int,
  tokens_used int,
  input jsonb,
  output jsonb,
  error text,
  created_at timestamptz default now() not null
);

-- RLS for run_steps
alter table public.run_steps enable row level security;
create policy "Users can view own run steps" on public.run_steps
  for select using (
    exists (
      select 1 from public.runs
      where runs.id = run_steps.run_id
      and runs.user_id = auth.uid()
    )
  );
create policy "Users can insert own run steps" on public.run_steps
  for insert with check (
    exists (
      select 1 from public.runs
      where runs.id = run_steps.run_id
      and runs.user_id = auth.uid()
    )
  );

-- API Keys Table
create table public.api_keys (
  id uuid default uuid_generate_v4() primary key,
  name text not null,
  key_hash text not null,
  key_preview text not null,
  permissions text[] default array[]::text[],
  last_used_at timestamptz,
  expires_at timestamptz,
  user_id uuid references auth.users not null,
  created_at timestamptz default now() not null
);

-- RLS for api_keys
alter table public.api_keys enable row level security;
create policy "Users can view own api keys" on public.api_keys
  for select using (auth.uid() = user_id);
create policy "Users can insert own api keys" on public.api_keys
  for insert with check (auth.uid() = user_id);
create policy "Users can delete own api keys" on public.api_keys
  for delete using (auth.uid() = user_id);

-- Realtime subscriptions
alter publication supabase_realtime add table public.sandboxes;
alter publication supabase_realtime add table public.agents;
alter publication supabase_realtime add table public.runs;
alter publication supabase_realtime add table public.run_steps;
