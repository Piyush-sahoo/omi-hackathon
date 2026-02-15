"""
Handler for immediate call actions.
"""
from vapi_service import VapiService
from rich.console import Console

console = Console()


class CallActionHandler:
    """Handle immediate call actions via Vapi."""
    
    def __init__(self, vapi_service: VapiService):
        """Initialize with Vapi service."""
        self.vapi_service = vapi_service
    
    def trigger_immediate_call(
        self,
        target_phone: str,
        message: str,
        target_person: str = "there"
    ) -> dict:
        """
        Trigger an immediate Vapi call to deliver a message.
        
        Args:
            target_phone: Phone number to call
            message: Message to deliver
            target_person: Name of person being called
            
        Returns:
            Result dictionary with call_id
        """
        console.print(f"\n📞 Triggering immediate call to {target_person}...", style="bold blue")
        console.print(f"Phone: {target_phone}")
        console.print(f"Message: {message}")
        
        try:
            # Format message for Vapi assistant
            # The assistant will deliver this message naturally
            formatted_message = f"Please deliver this message: {message}"
            
            # Create a simple commitment structure for the call
            call_data = [{
                "task": message,
                "deadline": "immediate",
                "related_person": target_person,
                "confidence": "strong"
            }]
            
            # Trigger call
            call_id = self.vapi_service.trigger_call(
                phone_number=target_phone,
                commitments=call_data,
                user_name=target_person
            )
            
            console.print(f"✅ Call triggered! Call ID: {call_id}", style="bold green")
            
            return {
                "success": True,
                "call_id": call_id,
                "target_phone": target_phone,
                "target_person": target_person,
                "message": message
            }
        
        except Exception as e:
            console.print(f"❌ Call failed: {str(e)}", style="bold red")
            return {
                "success": False,
                "error": str(e)
            }
