import os
import base64
from email.mime.text import MIMEText
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

SCOPES = ['https://www.googleapis.com/auth/gmail.compose']


class GmailService:
    """Service for creating Gmail drafts."""
    
    def __init__(self):
        """Initialize Gmail service with OAuth credentials."""
        self.creds = None
        self.service = None
        self._authenticate()
    
    def _authenticate(self):
        """Handle OAuth authentication."""
        # Check if token.json exists
        if os.path.exists('token.json'):
            self.creds = Credentials.from_authorized_user_file('token.json', SCOPES)
        
        # If no valid credentials, let user log in
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
            else:
                # Try to use credentials.json file (preferred method)
                if os.path.exists('credentials.json'):
                    flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
                    self.creds = flow.run_local_server(port=8000)
                else:
                    # Fallback to environment variables
                    client_id = os.getenv('GOOGLE_CLIENT_ID')
                    client_secret = os.getenv('GOOGLE_CLIENT_SECRET')
                    
                    if not client_id or not client_secret:
                        raise ValueError("Need either credentials.json or GOOGLE_CLIENT_ID/SECRET in .env")
                    
                    # Create credentials dict
                    client_config = {
                        "installed": {
                            "client_id": client_id,
                            "client_secret": client_secret,
                            "redirect_uris": ["http://localhost:8000/"],
                            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                            "token_uri": "https://oauth2.googleapis.com/token"
                        }
                    }
                    
                    flow = InstalledAppFlow.from_client_config(client_config, SCOPES)
                    self.creds = flow.run_local_server(port=8000)
            
            # Save credentials for next run
            with open('token.json', 'w') as token:
                token.write(self.creds.to_json())
        
        # Build service
        self.service = build('gmail', 'v1', credentials=self.creds)
    
    def create_draft(self, recipient: str, subject: str, body: str) -> str:
        """
        Create a Gmail draft.
        
        Args:
            recipient: Email address
            subject: Email subject
            body: Email body content
            
        Returns:
            Draft ID from Gmail API
        """
        try:
            # Create message
            message = MIMEText(body)
            message['to'] = recipient
            message['subject'] = subject
            
            # Encode message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
            
            # Create draft
            draft = {
                'message': {
                    'raw': raw_message
                }
            }
            
            result = self.service.users().drafts().create(
                userId='me',
                body=draft
            ).execute()
            
            draft_id = result['id']
            return draft_id
        
        except HttpError as error:
            raise Exception(f"Gmail API error: {error}")
    
    def create_draft_with_template(self, recipient: str, subject: str, summary: str) -> str:
        """
        Create a Gmail draft with a professional template.
        
        Args:
            recipient: Email address
            subject: Email subject
            summary: Brief summary to expand into email body
            
        Returns:
            Draft ID
        """
        # Create professional email body
        body = f"""Hi,

{summary}

Please let me know if you have any questions.

Best regards
"""
        
        return self.create_draft(recipient, subject, body)
