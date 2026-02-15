"""
Test script to check Omi API and fetch recent memories.
"""
import os
from dotenv import load_dotenv
from omi_client import OmiClient
from rich.console import Console
from rich.panel import Panel
import json

load_dotenv()
console = Console()

def test_omi_api():
    """Test Omi API connection and fetch recent memories."""
    
    api_key = os.getenv("OMI_API_KEY")
    if not api_key:
        console.print("❌ OMI_API_KEY not set", style="bold red")
        return
    
    console.print(Panel("🧪 Testing Omi API", style="bold green"))
    console.print(f"API Key: {api_key[:20]}...")
    
    try:
        client = OmiClient(api_key=api_key)
        
        # Fetch recent memories
        console.print("\n📋 Fetching recent memories...")
        memories = client.list_recent_memories(limit=5)
        
        console.print(f"✅ Found {len(memories)} memories\n")
        
        for i, memory in enumerate(memories, 1):
            console.print(f"Memory {i}:")
            console.print(f"  ID: {memory.get('id', 'N/A')}")
            console.print(f"  Created: {memory.get('created_at', 'N/A')}")
            
            # Try to get transcript
            try:
                memory_id = memory.get('id')
                if memory_id:
                    transcript = client.get_transcript(memory_id)
                    console.print(f"  Transcript: {transcript[:100]}...")
            except Exception as e:
                console.print(f"  Transcript: Error - {str(e)}")
            
            console.print()
        
        # Pretty print full response
        console.print(Panel("📦 Full API Response", style="cyan"))
        console.print(json.dumps(memories, indent=2))
        
    except Exception as e:
        console.print(f"❌ Error: {str(e)}", style="bold red")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_omi_api()
