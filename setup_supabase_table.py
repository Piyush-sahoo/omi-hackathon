"""
Automatically create the tasks table in Supabase.
"""
import os
from dotenv import load_dotenv
from supabase import create_client
from rich.console import Console
from rich.panel import Panel

load_dotenv()
console = Console()

def setup_table():
    """Create the tasks table in Supabase."""
    
    console.print(Panel("🔧 Setting Up Supabase Table", style="bold green"))
    
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    
    if not url or not key:
        console.print("❌ SUPABASE_URL and SUPABASE_KEY must be set", style="bold red")
        return
    
    console.print(f"URL: {url}")
    console.print(f"Key: {key[:20]}...")
    
    try:
        # Connect to Supabase
        console.print("\n🔌 Connecting to Supabase...")
        client = create_client(url, key)
        console.print("✅ Connected!")
        
        # SQL to create table
        sql = """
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
        drop policy if exists "Allow all operations on tasks" on tasks;
        create policy "Allow all operations on tasks"
          on tasks
          for all
          using (true)
          with check (true);
        """
        
        console.print("\n📝 Creating tasks table...")
        
        # Execute SQL using Supabase REST API
        result = client.rpc('exec_sql', {'sql': sql}).execute()
        
        console.print("✅ Table created successfully!")
        
        # Verify by trying to query the table
        console.print("\n🔍 Verifying table...")
        test_result = client.table('tasks').select("*").limit(1).execute()
        console.print("✅ Table verified and accessible!")
        
        console.print(Panel("✅ Setup Complete!", style="bold green"))
        console.print("\nYou can now run: python test_supabase.py")
        
    except Exception as e:
        console.print(f"\n⚠️  Note: {str(e)}", style="yellow")
        console.print("\nThe Supabase client library doesn't support direct SQL execution.")
        console.print("Please create the table manually using one of these methods:")
        console.print("\n1. Via Supabase Dashboard:")
        console.print("   - Go to https://supabase.com/dashboard")
        console.print("   - Select your project")
        console.print("   - Click 'SQL Editor'")
        console.print("   - Copy SQL from supabase_schema.sql")
        console.print("   - Click 'Run'")
        console.print("\n2. Via psql command line:")
        console.print("   - Use the connection string from Supabase settings")
        console.print("   - Run: psql <connection_string> -f supabase_schema.sql")


if __name__ == "__main__":
    setup_table()
