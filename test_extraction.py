"""
Test extraction without Omi API - using sample transcript.
"""
from extractor import CommitmentExtractor
from rich.console import Console
from rich.panel import Panel
import os
from dotenv import load_dotenv
import json

load_dotenv()
console = Console()

# Sample transcript for testing
SAMPLE_TRANSCRIPT = """
I'll send you the AI proposal by tonight 8 PM. 
Also, I need to email John at john@example.com about the quarterly report by Friday.
Let me research competitor pricing this week.
"""

def test_extraction():
    """Test commitment extraction with sample transcript."""
    
    console.print(Panel("🧪 Testing Commitment Extraction", style="bold green"))
    
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        console.print("❌ OPENAI_API_KEY not set", style="bold red")
        return
    
    # Initialize extractor
    extractor = CommitmentExtractor(api_key)
    
    # Show input
    console.print(Panel(f"Input Transcript:\n{SAMPLE_TRANSCRIPT}", style="cyan"))
    
    # Extract
    console.print("\n🤖 Extracting with OpenAI...")
    extracted = extractor.extract_from_transcript(SAMPLE_TRANSCRIPT)
    
    # Show results
    console.print(Panel("✨ Extraction Results", style="bold blue"))
    console.print(f"✅ Commitments: {len(extracted.commitments)}")
    console.print(f"📧 Emails to draft: {len(extracted.emails_to_draft)}")
    console.print(f"🔬 Research tasks: {len(extracted.research_tasks)}")
    
    # Detailed output
    console.print("\n📊 Detailed Results:")
    for i, commitment in enumerate(extracted.commitments, 1):
        console.print(f"\nCommitment {i}:")
        console.print(f"  Task: {commitment.task}")
        console.print(f"  Deadline: {commitment.deadline}")
        console.print(f"  Person: {commitment.related_person}")
        console.print(f"  Confidence: {commitment.confidence}")
    
    for i, email in enumerate(extracted.emails_to_draft, 1):
        console.print(f"\nEmail {i}:")
        console.print(f"  To: {email.recipient}")
        console.print(f"  Subject: {email.subject}")
        console.print(f"  Summary: {email.summary}")
    
    console.print(f"\nResearch Tasks: {extracted.research_tasks}")
    console.print(f"Notes: {extracted.notes}")
    
    # JSON output
    console.print("\n📦 JSON Output:")
    console.print(json.dumps(extracted.model_dump(), indent=2))


if __name__ == "__main__":
    test_extraction()
