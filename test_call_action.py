"""
Test the new "Call Someone" action feature.
"""
import os
from dotenv import load_dotenv
from intent_classifier import IntentClassifier
from vapi_service import VapiService
from call_action_handler import CallActionHandler
from rich.console import Console
from rich.panel import Panel

load_dotenv()
console = Console()

# Test transcripts
TEST_TRANSCRIPTS = [
    {
        "text": "Call John at +919876543210 and tell him I'm running 15 minutes late for the meeting",
        "expected_intent": "CALL_SOMEONE"
    },
    {
        "text": "Phone Sarah and let her know the proposal is ready",
        "expected_intent": "CALL_SOMEONE"
    },
    {
        "text": "I'll send the report to Mike by Friday",
        "expected_intent": "COMMITMENT"
    },
    {
        "text": "Call me at 5 PM with today's summary",
        "expected_intent": "SCHEDULE_CALL"
    }
]

def test_intent_classification():
    """Test intent classification."""
    
    console.print(Panel("🧪 Testing Intent Classification", style="bold green"))
    
    classifier = IntentClassifier(os.getenv("OPENAI_API_KEY"))
    
    for i, test in enumerate(TEST_TRANSCRIPTS, 1):
        console.print(f"\n{'='*80}")
        console.print(f"Test {i}: {test['text']}")
        console.print(f"Expected: {test['expected_intent']}")
        
        result = classifier.classify(test['text'])
        
        console.print(Panel(
            f"Intent: {result.get('intent')}\n"
            f"Confidence: {result.get('confidence')}\n"
            f"Target: {result.get('target_person', 'N/A')}\n"
            f"Phone: {result.get('target_phone', 'N/A')}\n"
            f"Message: {result.get('message', 'N/A')}",
            style="cyan"
        ))
        
        if result.get('intent') == test['expected_intent']:
            console.print("✅ PASS", style="bold green")
        else:
            console.print("❌ FAIL", style="bold red")


def test_call_action():
    """Test triggering an actual call."""
    
    console.print("\n" + "="*80)
    console.print(Panel("🧪 Testing Call Action Handler", style="bold green"))
    
    # Check Vapi credentials
    vapi_api_key = os.getenv("VAPI_API_KEY")
    vapi_assistant_id = os.getenv("VAPI_ASSISTANT_ID")
    vapi_phone_id = os.getenv("VAPI_PHONE_ID")
    
    if not all([vapi_api_key, vapi_assistant_id, vapi_phone_id]):
        console.print("❌ Vapi credentials not configured", style="bold red")
        return
    
    # Initialize services
    vapi = VapiService(vapi_api_key, vapi_assistant_id, vapi_phone_id)
    call_handler = CallActionHandler(vapi)
    
    # Test call (using your number for demo)
    console.print("\n⚠️  This will trigger an ACTUAL call to +919148227303")
    console.print("Uncomment the code below to test:\n")
    
    # Uncomment to trigger actual call:
    # result = call_handler.trigger_immediate_call(
    #     target_phone="+919148227303",
    #     message="This is a test message from your Omi assistant. The call action feature is working!",
    #     target_person="Piyush"
    # )
    # 
    # if result.get("success"):
    #     console.print(f"✅ Call triggered! Call ID: {result.get('call_id')}", style="bold green")
    # else:
    #     console.print(f"❌ Call failed: {result.get('error')}", style="bold red")
    
    console.print("✅ Call handler is ready!", style="bold green")


if __name__ == "__main__":
    test_intent_classification()
    test_call_action()
