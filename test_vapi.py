"""
Test Vapi voice agent integration.
"""
import os
from dotenv import load_dotenv
from vapi_service import VapiService
from rich.console import Console
from rich.panel import Panel

load_dotenv()
console = Console()

# Sample commitments for testing
SAMPLE_COMMITMENTS = [
    {
        "task": "Send AI proposal",
        "deadline": "tonight 8 PM",
        "related_person": "John",
        "confidence": "strong"
    },
    {
        "task": "Email quarterly report",
        "deadline": "Friday",
        "related_person": "Sarah",
        "confidence": "strong"
    },
    {
        "task": "Research competitor pricing",
        "deadline": "this week",
        "related_person": "",
        "confidence": "strong"
    }
]

def test_vapi():
    """Test Vapi service."""
    
    console.print(Panel("🧪 Testing Vapi Integration", style="bold green"))
    
    # Get credentials
    api_key = os.getenv("VAPI_API_KEY")
    assistant_id = os.getenv("VAPI_ASSISTANT_ID")
    phone_id = os.getenv("VAPI_PHONE_ID")
    user_phone = os.getenv("USER_PHONE_NUMBER")
    
    console.print(f"API Key: {'✅ Set' if api_key else '❌ Missing'}")
    console.print(f"Assistant ID: {'✅ Set' if assistant_id else '❌ Missing'}")
    console.print(f"Phone ID: {phone_id if phone_id else '❌ Missing'}")
    console.print(f"User Phone: {user_phone if user_phone else '❌ Missing'}")
    
    if not all([api_key, assistant_id, phone_id, user_phone]):
        console.print("\n❌ Missing Vapi credentials", style="bold red")
        console.print("\nPlease set in .env:")
        console.print("  VAPI_API_KEY=your_api_key")
        console.print("  VAPI_ASSISTANT_ID=your_assistant_id")
        console.print("  VAPI_PHONE_ID=d377a782-e722-47ca-939d-3d267627f8cc")
        console.print("  USER_PHONE_NUMBER=+1234567890")
        return
    
    try:
        # Initialize service
        console.print("\n🔌 Initializing Vapi service...")
        vapi = VapiService(api_key, assistant_id, phone_id)
        console.print("✅ Service initialized")
        
        # Test: Format summary
        console.print("\n📝 Formatting summary...")
        summary = vapi.format_summary(SAMPLE_COMMITMENTS)
        console.print(Panel(f"Summary:\n{summary}", style="cyan"))
        
        # Test: Trigger call (optional - uncomment to actually make a call)
        console.print("\n📞 Ready to trigger call")
        console.print(f"To: {user_phone}")
        console.print("\n⚠️  Uncomment the code below to actually trigger the call")
        
        # Uncomment to trigger actual call:
        # console.print("\n📞 Triggering call...")
        # call_id = vapi.trigger_call(user_phone, summary)
        # console.print(Panel(f"✅ Call Triggered!\nCall ID: {call_id}", style="bold green"))
        
        console.print("\n✅ Vapi service is ready!", style="bold green")
        console.print("\nTo trigger a call, run: python nightly_summary.py")
        console.print("Or use the API: POST http://localhost:8000/trigger-summary")
        
    except Exception as e:
        console.print(f"\n❌ Error: {str(e)}", style="bold red")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_vapi()
