import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich import print_json
import json
from datetime import datetime, timedelta

from models import OmiWebhookRequest, ProcessingResult
from omi_client import OmiClient
from extractor import CommitmentExtractor
from intent_classifier import IntentClassifier
from gmail_service import GmailService
from supabase_service import SupabaseService
from vapi_service import VapiService
from call_action_handler import CallActionHandler
from webhook_handler import WebhookHandler
from transcript_buffer import TranscriptBuffer
from agent_tools import AgentOrchestrator
from research_service import ResearchService
from google_docs_service import GoogleDocsService
from google_calendar_service import GoogleCalendarService

# Load environment variables
load_dotenv()

# Initialize console for rich output
console = Console()

# Initialize FastAPI app
app = FastAPI(title="Omi Executive Assistant")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize clients
omi_client = OmiClient(api_key=os.getenv("OMI_API_KEY"))
extractor = CommitmentExtractor(openai_api_key=os.getenv("OPENAI_API_KEY"))
intent_classifier = IntentClassifier(openai_api_key=os.getenv("OPENAI_API_KEY"))

# Initialize Gmail service
gmail_service = None
try:
    # Check if token.json exists and is valid
    if os.path.exists('token.json'):
        gmail_service = GmailService()
        console.print("✅ Gmail service initialized", style="green")
    else:
        console.print("⚠️  Gmail not authenticated. Run authentication separately if needed.", style="yellow")
except Exception as e:
    console.print(f"⚠️  Gmail service not available: {str(e)}", style="yellow")
    console.print("Gmail will be disabled. You can enable it later by authenticating.", style="yellow")

# Initialize Supabase service
supabase_service = None
try:
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")
    if supabase_url and supabase_key:
        supabase_service = SupabaseService(supabase_url, supabase_key)
        console.print("✅ Supabase service initialized", style="green")
    else:
        console.print("⚠️  Supabase credentials not configured", style="yellow")
except Exception as e:
    console.print(f"⚠️  Supabase service not available: {str(e)}", style="yellow")

# Initialize Vapi service for call actions
vapi_service = None
call_handler = None
try:
    vapi_api_key = os.getenv("VAPI_API_KEY")
    vapi_assistant_id = os.getenv("VAPI_ASSISTANT_ID")
    vapi_phone_id = os.getenv("VAPI_PHONE_ID")
    if all([vapi_api_key, vapi_assistant_id, vapi_phone_id]):
        vapi_service = VapiService(vapi_api_key, vapi_assistant_id, vapi_phone_id)
        call_handler = CallActionHandler(vapi_service)
        console.print("✅ Vapi call action handler initialized", style="green")
    else:
        console.print("⚠️  Vapi credentials not configured", style="yellow")
except Exception as e:
    console.print(f"⚠️  Vapi service not available: {str(e)}", style="yellow")

# Initialize webhook handler
webhook_handler = WebhookHandler(
    omi_client=omi_client,
    extractor=extractor,
    intent_classifier=intent_classifier,
    gmail_service=gmail_service,
    supabase_service=supabase_service,
    call_handler=call_handler
)

# Initialize transcript buffer for real-time chunks (60 second timeout, 1000 char context)
transcript_buffer = TranscriptBuffer(max_chunks=100, timeout_seconds=60)

# Track recent actions to prevent duplicates
recent_actions = {}  # session_id -> {action_type: timestamp}

# Initialize Research Service
research_service = None
try:
    searchapi_key = os.getenv("SEARCHAPI_KEY")
    if searchapi_key:
        research_service = ResearchService(searchapi_key, os.getenv("OPENAI_API_KEY"))
        console.print("✅ Research service initialized", style="green")
    else:
        console.print("⚠️  SearchApi key not configured", style="yellow")
except Exception as e:
    console.print(f"⚠️  Research service not available: {str(e)}", style="yellow")

# Initialize Google Docs Service
docs_service = None
try:
    if os.path.exists("credentials.json"):
        docs_service = GoogleDocsService()
        console.print("✅ Google Docs service initialized", style="green")
    else:
        console.print("⚠️  Google Docs credentials not found (credentials.json)", style="yellow")
except Exception as e:
    console.print(f"⚠️  Google Docs service not available: {str(e)}", style="yellow")

# Initialize Google Calendar Service
calendar_service = None
try:
    if os.path.exists("credentials.json"):
        calendar_service = GoogleCalendarService()
        console.print("✅ Google Calendar service initialized", style="green")
    else:
        console.print("⚠️  Google Calendar credentials not found (credentials.json)", style="yellow")
except Exception as e:
    console.print(f"⚠️  Google Calendar service not available: {str(e)}", style="yellow")

# Initialize AI Agent with function calling
agent = AgentOrchestrator(
    openai_api_key=os.getenv("OPENAI_API_KEY"),
    vapi_service=vapi_service,
    gmail_service=gmail_service,
    supabase_service=supabase_service,
    omi_client=omi_client,
    research_service=research_service,
    docs_service=docs_service,
    calendar_service=calendar_service
)

console.print("✅ AI Agent initialized with function calling", style="green")


def extract_user_intents(transcript: str) -> list:
    """Extract user intents/actions from transcript using simple keyword matching."""
    intents = []
    transcript_lower = transcript.lower()
    
    # Define intent patterns
    patterns = {
        "call": ["call me", "give me a call", "phone me"],
        "research": ["research", "look up", "find information about", "search for"],
        "create_doc": ["create doc", "make a document", "google doc", "write a document"],
        "schedule": ["schedule", "book calendar", "set up meeting", "create event"],
        "email": ["send email", "draft email", "email", "write to"],
        "summary": ["day summary", "what did i do", "summarize my day"],
        "task": ["remind me", "add task", "create task", "to do"]
    }
    
    for intent_type, keywords in patterns.items():
        for keyword in keywords:
            if keyword in transcript_lower:
                # Extract context around the keyword
                start = max(0, transcript_lower.find(keyword) - 20)
                end = min(len(transcript), transcript_lower.find(keyword) + len(keyword) + 50)
                context = transcript[start:end].strip()
                
                intents.append({
                    "action": intent_type.replace("_", " ").title(),
                    "details": context
                })
                break
    
    return intents if intents else [{"action": "General Conversation", "details": transcript[:100]}]


console.print("✅ AI Agent initialized with function calling", style="green")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "Omi Executive Assistant",
        "gmail_enabled": gmail_service is not None,
        "supabase_enabled": supabase_service is not None
    }


# Store for frontend dashboard
dashboard_data = {
    "conversations": [],
    "actions": [],
    "user_intents": []
}


@app.get("/api/conversations")
async def get_conversations():
    """Get conversation history for dashboard."""
    return {"conversations": dashboard_data["conversations"][-20:]}  # Last 20


@app.get("/api/actions")
async def get_actions():
    """Get Omi actions for dashboard."""
    return {"actions": dashboard_data["actions"][-20:]}  # Last 20


@app.get("/api/user-intents")
async def get_user_intents():
    """Get user intents extracted from transcripts."""
    return {"intents": dashboard_data["user_intents"][-20:]}  # Last 20


@app.get("/api/summary")
async def get_summary():
    """Get day summary."""
    try:
        result = agent._get_day_summary()
        return {"summary": result.get("summary", "No summary available")}
    except:
        return {"summary": "No summary available"}


@app.get("/api/tools")
async def get_tools():
    """Get available tools."""
    tools = [
        {"icon": "📞", "name": "Phone Calls", "description": "Make calls via Vapi"},
        {"icon": "🔍", "name": "Web Research", "description": "Search and summarize topics"},
        {"icon": "📄", "name": "Google Docs", "description": "Create and share documents"},
        {"icon": "📅", "name": "Calendar", "description": "Schedule events and meetings"},
        {"icon": "✉️", "name": "Gmail", "description": "Create email drafts"},
        {"icon": "💾", "name": "Storage", "description": "Store conversations and tasks"},
        {"icon": "📋", "name": "Tasks", "description": "Manage commitments"},
        {"icon": "📊", "name": "Summaries", "description": "Get day summaries"},
    ]
    return {"tools": tools}


@app.post("/omi-webhook")
async def handle_omi_webhook(request: dict):
    """
    Webhook endpoint that receives transcripts from Omi.
    Buffers chunks and processes when action keywords detected.
    """
    console.print(Panel("📡 Omi Webhook Received", style="bold cyan"))
    
    try:
        # Extract transcript from Omi payload
        transcript_chunk = None
        session_id = request.get("session_id", request.get("uid", "unknown"))
        
        # Case 1: Segments format (real-time)
        if "segments" in request:
            segments = request.get("segments", [])
            transcript_chunk = " ".join([seg.get("text", "") for seg in segments])
        
        # Case 2: Direct transcript
        elif "transcript" in request:
            transcript_chunk = request.get("transcript")
        
        # Case 3: Memory-based format
        elif "memory_id" in request:
            memory_id = request.get("memory_id")
            console.print(f"💾 Memory ID: {memory_id}")
            transcript_chunk = omi_client.get_transcript(memory_id)
        
        if not transcript_chunk:
            return {"status": "no_transcript"}
        
        # Add chunk to buffer (but don't process yet)
        combined_transcript = transcript_buffer.add_chunk(session_id, transcript_chunk)
        
        # Keep only last 1000 characters for processing
        if len(combined_transcript) > 1000:
            combined_transcript = combined_transcript[-1000:]
        
        # Display current chunk and buffered context
        console.print(Panel(f"Current Chunk:\n{transcript_chunk}", style="cyan"))
        console.print(f"📝 Buffered Context ({len(combined_transcript)} chars):\n{combined_transcript[:200]}...", style="dim")
        
        # Store conversation in dashboard
        dashboard_data["conversations"].append({
            "timestamp": datetime.now().isoformat(),
            "transcript": combined_transcript,
            "summary": ""
        })
        
        # Extract user intents from transcript
        user_intents = extract_user_intents(combined_transcript)
        for intent in user_intents:
            dashboard_data["user_intents"].append({
                "timestamp": datetime.now().isoformat(),
                "intent": intent["action"],
                "details": intent["details"]
            })
        
        # Check for action keywords - if found, process immediately
        action_keywords = [
            "research", "create", "make", "schedule", "call me", "give me a call",
            "send email", "draft", "document", "google doc", "calendar",
            "extract", "summarize", "tell me", "get", "retrieve", "fetch"
        ]
        
        should_process = any(keyword in combined_transcript.lower() for keyword in action_keywords)
        
        if should_process and len(combined_transcript.split()) > 10:  # At least 10 words
            console.print("\n🎯 Action keywords detected! Processing now...", style="bold green")
            
            # Check if we recently processed this session (prevent duplicate actions)
            now = datetime.now()
            
            if session_id in recent_actions:
                last_action_time = recent_actions[session_id]
                if (now - last_action_time).total_seconds() < 15:  # 15 second cooldown
                    console.print("⏸️  Cooldown active - skipping duplicate processing", style="yellow")
                    return {"status": "cooldown", "message": "Action recently processed"}
            
            # Process with AI Agent
            result = agent.process_with_agent(combined_transcript)
            
            if result.get("success") and result.get("actions"):
                console.print(Panel(f"✨ Actions Taken: {len(result['actions'])} (in {result.get('iterations', 1)} iterations)", style="bold green"))
                
                # Store actions in dashboard
                for i, action in enumerate(result["actions"], 1):
                    success = action['result'].get('success', False)
                    status = "✅" if success else "❌"
                    console.print(f"  {i}. {status} {action['tool']}", style="green" if success else "red")
                    
                    dashboard_data["actions"].append({
                        "timestamp": datetime.now().isoformat(),
                        "tool": action['tool'],
                        "arguments": action['arguments'],
                        "result": action['result'],
                        "success": success
                    })
                
                # Mark this session as recently processed
                recent_actions[session_id] = now
                
                # Clear buffer after successful actions to prevent re-processing
                transcript_buffer.clear_session(session_id)
                
                return result
            else:
                console.print("⏳ Waiting for more context or conversation to complete...", style="yellow")
        
        console.print("⏳ Waiting for more context or conversation to complete...", style="yellow")
        
        # Just acknowledge - full processing happens when action keywords detected or in conversation-events
        return {"status": "buffered", "chunks": len(combined_transcript.split())}
    
    except Exception as e:
        console.print(f"\n❌ Error: {str(e)}", style="bold red")
        import traceback
        traceback.print_exc()
        return {"status": "error", "message": str(e)}


@app.get("/oauth2callback")
async def oauth_callback(code: str):
    """OAuth callback for Gmail authentication (Phase 2)."""
    return {"message": "OAuth callback - to be implemented in Phase 2"}


@app.post("/trigger-summary")
async def trigger_nightly_summary():
    """Manual trigger for nightly summary."""
    from nightly_summary import run_nightly_summary
    
    console.print(Panel("🌙 Manual Summary Trigger", style="bold blue"))
    
    result = await run_nightly_summary()
    
    return result


@app.post("/conversation-events")
async def handle_conversation_events(request: dict):
    """
    Webhook for Omi conversation events (conversation completed).
    This is where we process the FULL conversation and take actions.
    """
    console.print(Panel("💬 Conversation Completed - Processing Now", style="bold magenta"))
    
    try:
        memory_id = request.get("memory_id")
        session_id = request.get("session_id", request.get("uid", "unknown"))
        
        if memory_id:
            # Fetch full memory from Omi
            console.print(f"💾 Fetching memory: {memory_id}")
            memory = omi_client.get_memory(memory_id)
            transcript = omi_client.get_transcript(memory_id)
            
            console.print(f"📝 Full transcript length: {len(transcript)} chars")
            console.print(Panel(f"Transcript:\n{transcript[:300]}...", style="cyan"))
            
            # Step 1: Store conversation in Supabase
            console.print("\n💾 Step 1: Storing conversation...")
            store_result = agent._store_conversation(
                transcript=transcript,
                summary=memory.get("structured", {}).get("overview", "")
            )
            console.print(f"✅ Stored: {store_result}", style="green")
            
            # Step 2: Process with AI Agent to determine actions
            console.print("\n🤖 Step 2: Processing with AI Agent...")
            agent_result = agent.process_with_agent(transcript)
            
            if agent_result.get("success") and agent_result.get("actions"):
                console.print(Panel(f"✨ Actions Taken: {len(agent_result['actions'])}", style="bold green"))
                for action in agent_result["actions"]:
                    console.print(f"  → {action['tool']}: {action['result']}", style="dim")
            
            # Clear buffer for this session
            transcript_buffer.clear_session(session_id)
            
            return {
                "status": "success",
                "memory_id": memory_id,
                "stored": store_result,
                "actions": agent_result
            }
        
        return {"status": "no_memory_id"}
    
    except Exception as e:
        console.print(f"❌ Error: {str(e)}", style="bold red")
        import traceback
        traceback.print_exc()
        return {"status": "error", "message": str(e)}


@app.post("/day-summary")
async def handle_day_summary(request: dict):
    """
    Webhook for Omi day summary events.
    Retrieves day summary and triggers a call to the user.
    """
    console.print(Panel("📊 Day Summary Event Received", style="bold green"))
    
    try:
        # Get day summary from Omi
        summary_result = agent._get_day_summary()
        
        if summary_result.get("success"):
            summary_text = summary_result.get("summary", "No activities today")
            console.print(f"📋 Summary: {summary_text[:200]}...")
            
            # Trigger call to user with summary
            call_result = agent._trigger_call(
                person_name="User",
                phone_number="+919148227303",
                message=f"Here's your day summary: {summary_text}"
            )
            
            console.print(f"✅ Call triggered: {call_result}", style="green")
            
            return {
                "status": "success",
                "summary": summary_result,
                "call": call_result
            }
        else:
            return {"status": "error", "message": "Failed to get summary"}
    
    except Exception as e:
        console.print(f"❌ Error: {str(e)}", style="bold red")
        return {"status": "error", "message": str(e)}


if __name__ == "__main__":
    import uvicorn
    console.print(Panel("🚀 Starting Omi Executive Assistant", style="bold green"))
    console.print("Server running at: http://localhost:8000")
    console.print("Webhook endpoint: http://localhost:8000/omi-webhook")
    console.print("Health check: http://localhost:8000/health")
    uvicorn.run(app, host="0.0.0.0", port=8000)
