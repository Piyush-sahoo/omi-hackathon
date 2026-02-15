"""
Test Gmail draft creation.
Run this to authenticate and test draft creation.
"""
from gmail_service import GmailService
from rich.console import Console
from rich.panel import Panel

console = Console()

def test_gmail():
    """Test Gmail authentication and draft creation."""
    
    console.print(Panel("🧪 Testing Gmail Integration", style="bold green"))
    
    try:
        # Initialize service (will trigger OAuth if needed)
        console.print("\n🔐 Authenticating with Gmail...")
        gmail = GmailService()
        console.print("✅ Authentication successful!")
        
        # Create test draft
        console.print("\n📧 Creating test draft...")
        draft_id = gmail.create_draft_with_template(
            recipient="test@example.com",
            subject="Test Draft from Omi Assistant",
            summary="This is a test email created by the Omi Executive Assistant. It demonstrates automatic draft creation from extracted commitments."
        )
        
        console.print(Panel(f"✅ Draft Created!\nDraft ID: {draft_id}", style="bold blue"))
        console.print("\n👉 Check your Gmail drafts to see the email!")
        
    except Exception as e:
        console.print(f"\n❌ Error: {str(e)}", style="bold red")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_gmail()
