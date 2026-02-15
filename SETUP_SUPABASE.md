# Supabase Setup Guide

## Step 1: Create the Tasks Table

1. Go to your Supabase dashboard: https://supabase.com/dashboard
2. Select your project: `jpestbfcxugfepziztxl`
3. Click on "SQL Editor" in the left sidebar
4. Click "New Query"
5. Copy and paste the SQL from `supabase_schema.sql`:

```sql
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

-- Create indexes
create index if not exists idx_tasks_status on tasks(status);
create index if not exists idx_tasks_created_at on tasks(created_at desc);

-- Enable RLS
alter table tasks enable row level security;

-- Create policy
create policy "Allow all operations on tasks"
  on tasks
  for all
  using (true)
  with check (true);
```

6. Click "Run" to execute the SQL
7. You should see "Success. No rows returned"

## Step 2: Verify the Table

1. Click on "Table Editor" in the left sidebar
2. You should see the "tasks" table listed
3. Click on it to see the columns

## Step 3: Test the Connection

Run the test script:
```bash
python test_supabase.py
```

You should see:
- ✅ Connected successfully!
- ✅ Commitment Stored!
- ✅ Found X pending commitments

## Troubleshooting

If you get "Could not find the table" error:
- Make sure you ran the SQL in the correct project
- Check that the table appears in Table Editor
- Try refreshing the Supabase dashboard

If you get permission errors:
- Check that RLS policy was created
- Verify your API key has the correct permissions
