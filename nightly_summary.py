"""
Nightly summary job that queries pending commitments and triggers Vapi call.
"""
import os
from dotenv import load_dotenv
from supabase_service import SupabaseService
from vapi_service import VapiService
from rich.console import Console
from rich.panel import Panel

load_dotenv()
console = Console()


async def run_nightly_summary():
    """
    Execute nightly summary workflow.
    
    Steps:
    1. Query pending commitments from Supabase
    2. Format summary text
    3. Trigger Vapi call
    4. Log results
    """
    console.print(Panel("🌙 Running Nightly Summary", style="bold blue"))
    
    # Get environment variables
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")
    vapi_api_key = os.getenv("VAPI_API_KEY")
    vapi_assistant_id = os.getenv("VAPI_ASSISTANT_ID")
    vapi_phone_id = os.getenv("VAPI_PHONE_ID")
    user_phone = os.getenv("USER_PHONE_NUMBER")
    
    # Validate configuration
    if not all([supabase_url, supabase_key]):
        console.print("❌ Supabase credentials not configured", style="bold red")
        return {"success": False, "error": "Supabase not configured"}
    
    if not all([vapi_api_key, vapi_assistant_id, vapi_phone_id, user_phone]):
        console.print("❌ Vapi credentials not configured", style="bold red")
        return {"success": False, "error": "Vapi not configured"}
    
    try:
        # Step 1: Query pending commitments
        console.print("\n📋 Querying pending commitments...")
        supabase = SupabaseService(supabase_url, supabase_key)
        pending = supabase.get_pending_commitments()
        
        console.print(f"✅ Found {len(pending)} pending commitments")
        
        if not pending:
            console.print("✨ No pending commitments. Skipping call.", style="green")
            return {
                "success": True,
                "commitments_count": 0,
                "call_triggered": False,
                "message": "No pending commitments"
            }
        
        # Display commitments
        console.print("\n📊 Pending Commitments:")
        for i, commitment in enumerate(pending, 1):
            console.print(f"{i}. {commitment.get('task')} (by {commitment.get('deadline')})")
        
        # Step 2: Format summary
        console.print("\n📝 Formatting summary...")
        vapi = VapiService(vapi_api_key, vapi_assistant_id, vapi_phone_id)
        variables = vapi.format_summary(pending)
        
        console.print(Panel(
            f"User: {variables['user_name']}\n\n"
            f"Tasks:\n{variables['tasks_summary']}\n\n"
            f"Emails:\n{variables['pending_emails']}",
            style="cyan"
        ))
        
        # Step 3: Trigger Vapi call
        console.print(f"\n📞 Triggering call to {user_phone}...")
        call_id = vapi.trigger_call(user_phone, pending, user_name="there")
        
        console.print(Panel(f"✅ Call Triggered!\nCall ID: {call_id}", style="bold green"))
        
        return {
            "success": True,
            "commitments_count": len(pending),
            "call_triggered": True,
            "call_id": call_id,
            "variables": variables
        }
    
    except Exception as e:
        console.print(f"\n❌ Error: {str(e)}", style="bold red")
        return {
            "success": False,
            "error": str(e)
        }


def main():
    """Main entry point for testing."""
    import asyncio
    result = asyncio.run(run_nightly_summary())
    
    console.print("\n" + "="*80)
    console.print("📊 Summary Result:")
    console.print(result)


if __name__ == "__main__":
    main()
