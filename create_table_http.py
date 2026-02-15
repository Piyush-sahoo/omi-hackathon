"""
Create Supabase table using HTTP API directly.
"""
import os
import requests
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel

load_dotenv()
console = Console()

def create_table_via_http():
    """Create table using Supabase HTTP API."""
    
    console.print(Panel("🔧 Creating Supabase Table via HTTP", style="bold green"))
    
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    
    if not url or not key:
        console.print("❌ SUPABASE_URL and SUPABASE_KEY must be set", style="bold red")
        return
    
    # Extract project ref from URL
    project_ref = url.replace("https://", "").replace(".supabase.co", "")
    
    console.print(f"Project: {project_ref}")
    
    # Try to create table by inserting a test record (will create table if doesn't exist)
    console.print("\n📝 Attempting to access/create tasks table...")
    
    # First, let's just try to query - if table doesn't exist, we'll get an error
    headers = {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json"
    }
    
    # Try to select from table
    select_url = f"{url}/rest/v1/tasks?select=*&limit=1"
    
    try:
        response = requests.get(select_url, headers=headers)
        
        if response.status_code == 200:
            console.print("✅ Table already exists!")
            console.print("\nRun: python test_supabase.py")
        else:
            console.print(f"⚠️  Table doesn't exist (Status: {response.status_code})")
            console.print(f"Response: {response.text}")
            
            console.print("\n" + "="*80)
            console.print("📋 MANUAL SETUP REQUIRED")
            console.print("="*80)
            console.print("\n1. Open: https://supabase.com/dashboard/project/" + project_ref + "/editor")
            console.print("\n2. Click 'SQL Editor' in the left sidebar")
            console.print("\n3. Click '+ New query'")
            console.print("\n4. Copy and paste this SQL:\n")
            
            sql = """create table if not exists tasks (
  id uuid default gen_random_uuid() primary key,
  task text not null,
  deadline text,
  related_person text,
  confidence text check (confidence in ('strong', 'weak')),
  status text default 'pending' check (status in ('pending', 'completed', 'cancelled')),
  gmail_draft_id text,
  created_at timestamp default now()
);

create index if not exists idx_tasks_status on tasks(status);
create index if not exists idx_tasks_created_at on tasks(created_at desc);

alter table tasks enable row level security;

drop policy if exists "Allow all operations on tasks" on tasks;
create policy "Allow all operations on tasks"
  on tasks
  for all
  using (true)
  with check (true);"""
            
            console.print(sql)
            console.print("\n5. Click 'Run' (or press Ctrl+Enter)")
            console.print("\n6. You should see 'Success. No rows returned'")
            console.print("\n7. Then run: python test_supabase.py")
            console.print("\n" + "="*80)
            
    except Exception as e:
        console.print(f"❌ Error: {str(e)}", style="bold red")


if __name__ == "__main__":
    create_table_via_http()
