-- Supabase Schema for Omi Executive Assistant
-- Run this in your Supabase SQL Editor

-- Create tasks table
create table if not exists tasks (
  id uuid default gen_random_uuid() primary key,
  task text not null,
  deadline text,
  related_person text,
  confidence text check (confidence in ('strong', 'weak')),
  status text default 'pending' check (status in ('pending', 'completed', 'cancelled')),
  gmail_draft_id text,
  created_at timestamp default now()
);

-- Create index on status for faster queries
create index if not exists idx_tasks_status on tasks(status);

-- Create index on created_at for sorting
create index if not exists idx_tasks_created_at on tasks(created_at desc);

-- Enable Row Level Security (RLS)
alter table tasks enable row level security;

-- Create policy to allow all operations (adjust based on your security needs)
create policy "Allow all operations on tasks"
  on tasks
  for all
  using (true)
  with check (true);

-- Create conversations table for storing full transcripts
create table if not exists conversations (
  id uuid default gen_random_uuid() primary key,
  transcript text not null,
  summary text,
  created_at timestamp default now()
);

-- Create index on created_at for sorting
create index if not exists idx_conversations_created_at on conversations(created_at desc);

-- Enable Row Level Security (RLS)
alter table conversations enable row level security;

-- Create policy to allow all operations
create policy "Allow all operations on conversations"
  on conversations
  for all
  using (true)
  with check (true);
