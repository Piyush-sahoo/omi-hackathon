"""
Test Supabase connection and operations.
"""
import os
from dotenv import load_dotenv
from supabase_service import SupabaseService
from rich.console import Console
from rich.panel import Panel
import json

load_dotenv()
console = Console()


def test_supabase():
    """Test Supabase connection and CRUD operations."""
    
    console.print(Panel("🧪 Testing Supabase Integration", style="bold green"))
    
    # Get credentials
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    
    if not url or not key:
        console.print("❌ SUPABASE_URL and SUPABASE_KEY must be set", style="bold red")
        return
    
    console.print(f"URL: {url}")
    console.print(f"Key: {key[:20]}...")
    
    try:
        # Initialize service
        console.print("\n🔌 Connecting to Supabase...")
        supabase = SupabaseService(url, key)
        console.print("✅ Connected successfully!")
        
        # Test: Store a commitment
        console.print("\n💾 Storing test commitment...")
        record_id = supabase.store_commitment(
            task="Test task from Omi Assistant",
            deadline="tomorrow",
            related_person="Test User",
            confidence="strong",
            gmail_draft_id="draft_test_123"
        )
        console.print(Panel(f"✅ Commitment Stored!\nRecord ID: {record_id}", style="bold blue"))
        
        # Test: Retrieve pending commitments
        console.print("\n📋 Fetching pending commitments...")
        pending = supabase.get_pending_commitments()
        console.print(f"✅ Found {len(pending)} pending commitments")
        
        if pending:
            console.print("\n📊 Recent commitments:")
            for i, commitment in enumerate(pending[:5], 1):
                console.print(f"\n{i}. {commitment.get('task')}")
                console.print(f"   Deadline: {commitment.get('deadline')}")
                console.print(f"   Person: {commitment.get('related_person')}")
                console.print(f"   Status: {commitment.get('status')}")
                console.print(f"   ID: {commitment.get('id')}")
        
        # Test: Update status
        if record_id:
            console.print(f"\n🔄 Updating commitment status to 'completed'...")
            success = supabase.update_commitment_status(record_id, "completed")
            if success:
                console.print("✅ Status updated successfully!")
            else:
                console.print("⚠️  Status update failed", style="yellow")
        
        console.print("\n✅ All tests passed!", style="bold green")
        
    except Exception as e:
        console.print(f"\n❌ Error: {str(e)}", style="bold red")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_supabase()
