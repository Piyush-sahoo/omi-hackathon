"""
Transcript buffer to accumulate chunks and maintain context.
"""
from typing import Dict, List
from datetime import datetime, timedelta
from collections import deque


class TranscriptBuffer:
    """Buffer transcript chunks to maintain context across real-time segments."""
    
    def __init__(self, max_chunks: int = 30, timeout_seconds: int = 10):
        """
        Initialize transcript buffer.
        
        Args:
            max_chunks: Maximum number of chunks to keep in buffer
            timeout_seconds: Clear buffer after this many seconds of inactivity
        """
        self.max_chunks = max_chunks
        self.timeout_seconds = timeout_seconds
        self.buffers: Dict[str, deque] = {}  # session_id -> deque of (timestamp, text)
        self.last_activity: Dict[str, datetime] = {}
    
    def add_chunk(self, session_id: str, text: str) -> str:
        """
        Add a transcript chunk to the buffer.
        
        Args:
            session_id: Session identifier (user ID or session ID)
            text: Transcript text chunk
            
        Returns:
            Combined transcript from recent chunks
        """
        now = datetime.now()
        
        # Initialize buffer for new session
        if session_id not in self.buffers:
            self.buffers[session_id] = deque(maxlen=self.max_chunks)
        
        # Check if we should clear buffer due to timeout
        if session_id in self.last_activity:
            time_since_last = (now - self.last_activity[session_id]).total_seconds()
            if time_since_last > self.timeout_seconds:
                # Clear old buffer - new conversation started
                self.buffers[session_id].clear()
        
        # Add new chunk
        self.buffers[session_id].append((now, text))
        self.last_activity[session_id] = now
        
        # Combine all chunks in buffer
        combined = " ".join([chunk[1] for chunk in self.buffers[session_id]])
        
        return combined
    
    def get_context(self, session_id: str, max_chars: int = 1000) -> str:
        """
        Get current buffered context for a session.
        
        Args:
            session_id: Session identifier
            max_chars: Maximum characters to return (default 1000)
            
        Returns:
            Combined transcript from buffer (last max_chars characters)
        """
        if session_id not in self.buffers:
            return ""
        
        combined = " ".join([chunk[1] for chunk in self.buffers[session_id]])
        
        # Return last max_chars characters
        if len(combined) > max_chars:
            return combined[-max_chars:]
        
        return combined
    
    def clear_session(self, session_id: str):
        """Clear buffer for a specific session."""
        if session_id in self.buffers:
            self.buffers[session_id].clear()
        if session_id in self.last_activity:
            del self.last_activity[session_id]
    
    def cleanup_old_sessions(self):
        """Remove sessions that have been inactive for too long."""
        now = datetime.now()
        sessions_to_remove = []
        
        for session_id, last_time in self.last_activity.items():
            if (now - last_time).total_seconds() > self.timeout_seconds * 2:
                sessions_to_remove.append(session_id)
        
        for session_id in sessions_to_remove:
            self.clear_session(session_id)
