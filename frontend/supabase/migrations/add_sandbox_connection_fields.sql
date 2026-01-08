-- Add connection fields to sandboxes table
ALTER TABLE public.sandboxes 
ADD COLUMN IF NOT EXISTS container_id text,
ADD COLUMN IF NOT EXISTS endpoint text,
ADD COLUMN IF NOT EXISTS port int DEFAULT 8443,
ADD COLUMN IF NOT EXISTS api_key text,
ADD COLUMN IF NOT EXISTS api_key_hash text;

-- Update disk_limit default to GB (10 GB)
ALTER TABLE public.sandboxes 
ALTER COLUMN disk_limit SET DEFAULT 10;
