"""
Google Calendar service for scheduling events.
"""
import os
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import pickle
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from rich.console import Console

console = Console()

# Scopes for Google Calendar
SCOPES = ['https://www.googleapis.com/auth/calendar']


class GoogleCalendarService:
    """Service for managing Google Calendar events."""
    
    def __init__(self, credentials_file: str = "credentials.json", token_file: str = "calendar_token.pickle"):
        """Initialize Google Calendar service with OAuth."""
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.creds = None
        self.service = None
        
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Google OAuth."""
        # Load existing token
        if os.path.exists(self.token_file):
            with open(self.token_file, 'rb') as token:
                self.creds = pickle.load(token)
        
        # Refresh or get new token
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, SCOPES)
                # Use port 3000 which is already in your redirect URIs
                self.creds = flow.run_local_server(port=3000)
            
            # Save token
            with open(self.token_file, 'wb') as token:
                pickle.dump(self.creds, token)
        
        # Build service
        self.service = build('calendar', 'v3', credentials=self.creds)
        
        console.print("✅ Google Calendar authenticated", style="green")
    
    def create_event(
        self,
        title: str,
        start_time: str,
        duration: int = 60,
        attendees: List[str] = None,
        description: str = "",
        location: str = ""
    ) -> Dict:
        """
        Create a calendar event.
        
        Args:
            title: Event title
            start_time: Start time (ISO format or datetime string)
            duration: Duration in minutes
            attendees: List of attendee email addresses
            description: Event description
            location: Event location
            
        Returns:
            Dictionary with event_id, link, and details
        """
        try:
            console.print(f"\n📅 Creating event: {title}", style="bold blue")
            
            # Parse start time
            if isinstance(start_time, str):
                start_dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            else:
                start_dt = start_time
            
            # Calculate end time
            end_dt = start_dt + timedelta(minutes=duration)
            
            # Build event
            event = {
                'summary': title,
                'description': description,
                'start': {
                    'dateTime': start_dt.isoformat(),
                    'timeZone': 'UTC',
                },
                'end': {
                    'dateTime': end_dt.isoformat(),
                    'timeZone': 'UTC',
                },
            }
            
            if location:
                event['location'] = location
            
            if attendees:
                event['attendees'] = [{'email': email} for email in attendees]
                event['sendUpdates'] = 'all'  # Send email invites
            
            # Create event
            created_event = self.service.events().insert(
                calendarId='primary',
                body=event,
                sendUpdates='all' if attendees else 'none'
            ).execute()
            
            event_id = created_event.get('id')
            event_link = created_event.get('htmlLink')
            
            console.print(f"✅ Event created: {event_id}", style="green")
            
            return {
                "success": True,
                "event_id": event_id,
                "link": event_link,
                "title": title,
                "start_time": start_dt.isoformat(),
                "end_time": end_dt.isoformat()
            }
        
        except HttpError as e:
            console.print(f"❌ Error creating event: {str(e)}", style="bold red")
            return {
                "success": False,
                "error": str(e)
            }
    
    def find_available_slots(
        self,
        date: str,
        duration: int = 60,
        attendees: List[str] = None
    ) -> List[Dict]:
        """
        Find available time slots for a meeting.
        
        Args:
            date: Date to check (YYYY-MM-DD)
            duration: Meeting duration in minutes
            attendees: List of attendee emails to check availability
            
        Returns:
            List of available time slots
        """
        try:
            console.print(f"\n🔍 Finding available slots for {date}", style="bold blue")
            
            # Parse date
            date_obj = datetime.strptime(date, "%Y-%m-%d")
            
            # Set time range (9 AM to 5 PM)
            time_min = date_obj.replace(hour=9, minute=0, second=0).isoformat() + 'Z'
            time_max = date_obj.replace(hour=17, minute=0, second=0).isoformat() + 'Z'
            
            # Query free/busy
            body = {
                "timeMin": time_min,
                "timeMax": time_max,
                "items": [{"id": "primary"}]
            }
            
            if attendees:
                body["items"].extend([{"id": email} for email in attendees])
            
            freebusy = self.service.freebusy().query(body=body).execute()
            
            # Extract busy periods
            busy_periods = []
            for calendar in freebusy.get('calendars', {}).values():
                busy_periods.extend(calendar.get('busy', []))
            
            # Find free slots
            available_slots = []
            current_time = datetime.fromisoformat(time_min.replace('Z', '+00:00'))
            end_time = datetime.fromisoformat(time_max.replace('Z', '+00:00'))
            
            while current_time + timedelta(minutes=duration) <= end_time:
                slot_end = current_time + timedelta(minutes=duration)
                
                # Check if slot overlaps with busy periods
                is_free = True
                for busy in busy_periods:
                    busy_start = datetime.fromisoformat(busy['start'].replace('Z', '+00:00'))
                    busy_end = datetime.fromisoformat(busy['end'].replace('Z', '+00:00'))
                    
                    if (current_time < busy_end and slot_end > busy_start):
                        is_free = False
                        break
                
                if is_free:
                    available_slots.append({
                        "start": current_time.isoformat(),
                        "end": slot_end.isoformat(),
                        "duration": duration
                    })
                
                # Move to next 30-minute slot
                current_time += timedelta(minutes=30)
            
            console.print(f"✅ Found {len(available_slots)} available slots", style="green")
            return available_slots
        
        except HttpError as e:
            console.print(f"❌ Error finding slots: {str(e)}", style="bold red")
            return []
    
    def add_attendees(self, event_id: str, attendees: List[str]) -> bool:
        """
        Add attendees to existing event.
        
        Args:
            event_id: Event ID
            attendees: List of email addresses
            
        Returns:
            True if successful
        """
        try:
            console.print(f"👥 Adding attendees to event: {event_id}", style="dim")
            
            # Get existing event
            event = self.service.events().get(
                calendarId='primary',
                eventId=event_id
            ).execute()
            
            # Add new attendees
            existing_attendees = event.get('attendees', [])
            new_attendees = [{'email': email} for email in attendees]
            event['attendees'] = existing_attendees + new_attendees
            
            # Update event
            self.service.events().update(
                calendarId='primary',
                eventId=event_id,
                body=event,
                sendUpdates='all'
            ).execute()
            
            console.print(f"✅ Attendees added", style="green")
            return True
        
        except HttpError as e:
            console.print(f"❌ Error adding attendees: {str(e)}", style="bold red")
            return False
