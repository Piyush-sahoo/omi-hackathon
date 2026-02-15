"""
Test the full pipeline: Extract → Gmail → Supabase
"""
import os
from dotenv import load_dotenv
from extractor import CommitmentExtractor
from gmail_service import GmailService
from supabase_service import SupabaseService
from rich.console import Console
from rich.panel import Panel

load_dotenv()
console = Console()

# Sample transcript
SAMPLE_TRANSCRIPT = """
I'll send you the AI proposal by tonight 8 PM. 
Also, I need to email Sarah at sarah@example.com about the quarterly report by Friday.
Let me research competitor pricing this week.
"""

def test_full_pipeline():
    """Test the complete pipeline."""
    
    console.print(Panel("🧪 Testing Full Pipeline", style="bold green"))
    console.print("Transcript → Extract → Gmail → Supabase\n")
    
    # Step 1: Extract
    console.print(Panel("Step 1: Extract Commitments", style="cyan"))
    extractor = CommitmentExtractor(os.getenv("OPENAI_API_KEY"))
    extracted = extractor.extract_from_transcript(SAMPLE_TRANSCRIPT)
    
    console.print(f"✅ Commitments: {len(extracted.commitments)}")
    console.print(f"✅ Emails: {len(extracted.emails_to_draft)}")
    console.print(f"✅ Research: {len(extracted.research_tasks)}")
    
    # Step 2: Gmail Drafts
    console.print("\n" + "="*80)
    console.print(Panel("Step 2: Create Gmail Drafts", style="cyan"))
    
    try:
        gmail = GmailService()
        draft_ids = []
        
        for email in extracted.emails_to_draft:
            draft_id = gmail.create_draft_with_template(
                recipient=email.recipient,
                subject=email.subject,
                summary=email.summary
            )
            draft_ids.append(draft_id)
            console.print(f"✅ Draft created: {draft_id}")
            console.print(f"   To: {email.recipient}")
            console.print(f"   Subject: {email.subject}")
        
        console.print(f"\n✅ Created {len(draft_ids)} Gmail drafts")
        
    except Exception as e:
        console.print(f"⚠️  Gmail: {str(e)}", style="yellow")
        console.print("Run 'python test_gmail.py' to authenticate", style="yellow")
        draft_ids = []
    
    # Step 3: Supabase Storage
    console.print("\n" + "="*80)
    console.print(Panel("Step 3: Store in Supabase", style="cyan"))
    
    supabase = SupabaseService(
        os.getenv("SUPABASE_URL"),
        os.getenv("SUPABASE_KEY")
    )
    
    record_ids = []
    for i, commitment in enumerate(extracted.commitments):
        draft_id = draft_ids[i] if i < len(draft_ids) else None
        
        record_id = supabase.store_commitment(
            task=commitment.task,
            deadline=commitment.deadline,
            related_person=commitment.related_person,
            confidence=commitment.confidence,
            gmail_draft_id=draft_id
        )
        record_ids.append(record_id)
        console.print(f"✅ Stored: {record_id}")
        console.print(f"   Task: {commitment.task}")
        console.print(f"   Deadline: {commitment.deadline}")
    
    console.print(f"\n✅ Stored {len(record_ids)} commitments")
    
    # Summary
    console.print("\n" + "="*80)
    console.print(Panel("✨ Pipeline Complete!", style="bold green"))
    console.print(f"✅ Extracted {len(extracted.commitments)} commitments")
    console.print(f"✅ Created {len(draft_ids)} Gmail drafts")
    console.print(f"✅ Stored {len(record_ids)} records in Supabase")
    
    console.print("\n📧 Check your Gmail drafts!")
    console.print("💾 Check your Supabase dashboard!")
    console.print("\n🚀 Ready for demo!")


if __name__ == "__main__":
    test_full_pipeline()
