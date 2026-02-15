import os
import requests
from typing import List, Dict, Optional


class OmiClient:
    """Client for interacting with Omi API to fetch memories and transcripts."""
    
    def __init__(self, api_key: str):
        """Initialize Omi client with API key."""
        self.api_key = api_key
        self.base_url = "https://api.omi.me"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    def get_memory(self, memory_id: str) -> Dict:
        """
        Fetch memory details by ID.
        
        Args:
            memory_id: Omi memory identifier
            
        Returns:
            Memory object with transcript and metadata
        """
        try:
            url = f"{self.base_url}/memories/{memory_id}"
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to fetch memory {memory_id}: {str(e)}")
    
    def get_transcript(self, memory_id: str) -> str:
        """
        Extract transcript text from memory.
        
        Args:
            memory_id: Omi memory identifier
            
        Returns:
            Full transcript text
        """
        memory = self.get_memory(memory_id)
        
        # Try different possible transcript locations in the response
        # Option 1: transcript_segments
        transcript_segments = memory.get("transcript_segments", [])
        if transcript_segments:
            transcript = " ".join([seg.get("text", "") for seg in transcript_segments])
            if transcript.strip():
                return transcript.strip()
        
        # Option 2: structured.transcript
        structured = memory.get("structured", {})
        transcript = structured.get("transcript", "")
        if transcript.strip():
            return transcript.strip()
        
        # Option 3: direct transcript field
        transcript = memory.get("transcript", "")
        if transcript.strip():
            return transcript.strip()
        
        # Option 4: transcripts array
        transcripts = memory.get("transcripts", [])
        if transcripts:
            transcript = " ".join([t.get("text", "") for t in transcripts])
            if transcript.strip():
                return transcript.strip()
        
        raise ValueError(f"No transcript found in memory {memory_id}")
    
    def list_recent_memories(self, limit: int = 10) -> List[Dict]:
        """
        Fetch recent memories for polling/testing.
        
        Args:
            limit: Maximum number of memories to return
            
        Returns:
            List of recent memory objects
        """
        try:
            url = f"{self.base_url}/memories"
            params = {"limit": limit}
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # Handle different response formats
            if isinstance(data, list):
                return data
            elif isinstance(data, dict) and "memories" in data:
                return data["memories"]
            else:
                return [data]
                
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to fetch recent memories: {str(e)}")
    
    def get_memories(self, limit: int = 50) -> List[Dict]:
        """
        Fetch conversations (new API endpoint).
        
        Args:
            limit: Maximum number of conversations to return
            
        Returns:
            List of conversation objects
        """
        try:
            url = f"{self.base_url}/v1/dev/user/conversations"
            params = {"limit": limit, "include_transcript": True}
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
                
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to fetch conversations: {str(e)}")
