"""
Vapi service for triggering AI voice agent calls.
"""
import requests
from typing import List, Dict


class VapiService:
    """Service for triggering Vapi voice agent calls."""
    
    def __init__(self, api_key: str, assistant_id: str, phone_id: str):
        """
        Initialize Vapi service.
        
        Args:
            api_key: Vapi API key
            assistant_id: Vapi assistant ID
            phone_id: Vapi phone number ID
        """
        self.api_key = api_key
        self.assistant_id = assistant_id
        self.phone_id = phone_id
        self.base_url = "https://api.vapi.ai"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def format_summary(self, commitments: List[Dict]) -> Dict[str, str]:
        """
        Format commitments into structured data for Vapi assistant variables.
        
        Args:
            commitments: List of commitment dictionaries
            
        Returns:
            Dictionary with user_name, tasks_summary, pending_emails
        """
        if not commitments:
            return {
                "user_name": "there",
                "tasks_summary": "No pending tasks",
                "pending_emails": "No drafted emails"
            }
        
        # Build tasks summary
        tasks_list = []
        emails_list = []
        
        for commitment in commitments:
            task = commitment.get("task", "Unknown task")
            deadline = commitment.get("deadline", "no deadline")
            person = commitment.get("related_person", "")
            gmail_draft_id = commitment.get("gmail_draft_id", "")
            
            # Format task entry
            task_entry = f"- {task}"
            if deadline and deadline.lower() != "not specified":
                task_entry += f" (Deadline: {deadline})"
            if person:
                task_entry += f" [Related to: {person}]"
            
            tasks_list.append(task_entry)
            
            # Check if this is an email task
            if gmail_draft_id or "email" in task.lower():
                email_entry = f"- Draft ready: {task}"
                if person:
                    email_entry += f" to {person}"
                emails_list.append(email_entry)
        
        return {
            "user_name": "there",
            "tasks_summary": "\n".join(tasks_list) if tasks_list else "No pending tasks",
            "pending_emails": "\n".join(emails_list) if emails_list else "No drafted emails"
        }
    
    def trigger_call(self, phone_number: str, commitments: List[Dict], user_name: str = "there") -> str:
        """
        Trigger Vapi voice agent call with proper variable formatting.
        
        Args:
            phone_number: User's phone number (E.164 format, e.g., +919148227303)
            commitments: List of commitment dictionaries
            user_name: User's name for personalization
            
        Returns:
            Call ID from Vapi
        """
        url = f"{self.base_url}/call"
        
        # Format commitments into variables
        variables = self.format_summary(commitments)
        variables["user_name"] = user_name
        
        payload = {
            "assistantId": self.assistant_id,
            "phoneNumberId": self.phone_id,
            "customer": {
                "number": phone_number
            },
            "assistantOverrides": {
                "variableValues": variables
            }
        }
        
        try:
            response = requests.post(url, json=payload, headers=self.headers, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            call_id = result.get("id", "")
            return call_id
        
        except requests.exceptions.RequestException as e:
            raise Exception(f"Vapi API error: {str(e)}")
    
    def get_call_status(self, call_id: str) -> Dict:
        """
        Get status of a Vapi call.
        
        Args:
            call_id: Vapi call ID
            
        Returns:
            Call status information
        """
        url = f"{self.base_url}/call/{call_id}"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to get call status: {str(e)}")
