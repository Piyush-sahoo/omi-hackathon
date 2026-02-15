"""
Supabase service for storing and retrieving commitments.
"""
from supabase import create_client, Client
from typing import List, Dict, Optional
from datetime import datetime


class SupabaseService:
    """Service for interacting with Supabase database."""
    
    def __init__(self, url: str, key: str):
        """Initialize Supabase client."""
        self.client: Client = create_client(url, key)
        self.table_name = "tasks"
    
    def store_commitment(
        self,
        task: str,
        deadline: str,
        related_person: str,
        confidence: str,
        gmail_draft_id: Optional[str] = None
    ) -> str:
        """
        Store commitment in tasks table.
        
        Args:
            task: Task description
            deadline: Deadline string
            related_person: Related person name
            confidence: Confidence level (strong/weak)
            gmail_draft_id: Optional Gmail draft ID
            
        Returns:
            UUID of created record
        """
        data = {
            "task": task,
            "deadline": deadline,
            "related_person": related_person,
            "confidence": confidence,
            "status": "pending",
            "gmail_draft_id": gmail_draft_id,
            "created_at": datetime.utcnow().isoformat()
        }
        
        result = self.client.table(self.table_name).insert(data).execute()
        
        if result.data and len(result.data) > 0:
            return result.data[0].get("id", "")
        else:
            raise Exception("Failed to store commitment in Supabase")
    
    def get_pending_commitments(self) -> List[Dict]:
        """
        Retrieve all pending commitments.
        
        Returns:
            List of commitment records with status='pending'
        """
        result = self.client.table(self.table_name)\
            .select("*")\
            .eq("status", "pending")\
            .order("created_at", desc=True)\
            .execute()
        
        return result.data if result.data else []
    
    def update_commitment_status(
        self,
        commitment_id: str,
        status: str
    ) -> bool:
        """
        Update commitment status.
        
        Args:
            commitment_id: UUID of commitment
            status: New status (pending/completed/cancelled)
            
        Returns:
            True if successful
        """
        result = self.client.table(self.table_name)\
            .update({"status": status})\
            .eq("id", commitment_id)\
            .execute()
        
        return result.data is not None and len(result.data) > 0
    
    def get_commitment_by_id(self, commitment_id: str) -> Optional[Dict]:
        """
        Get a single commitment by ID.
        
        Args:
            commitment_id: UUID of commitment
            
        Returns:
            Commitment record or None
        """
        result = self.client.table(self.table_name)\
            .select("*")\
            .eq("id", commitment_id)\
            .execute()
        
        if result.data and len(result.data) > 0:
            return result.data[0]
        return None
