"""
Google Docs service for creating and editing documents.
"""
import os
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import pickle
from typing import List, Dict, Optional
from rich.console import Console

console = Console()

# Scopes for Google Docs and Drive
SCOPES = [
    'https://www.googleapis.com/auth/documents',
    'https://www.googleapis.com/auth/drive.file'
]


class GoogleDocsService:
    """Service for creating and managing Google Docs."""
    
    def __init__(self, credentials_file: str = "credentials.json", token_file: str = "docs_token.pickle"):
        """Initialize Google Docs service with OAuth."""
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.creds = None
        self.docs_service = None
        self.drive_service = None
        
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
        
        # Build services
        self.docs_service = build('docs', 'v1', credentials=self.creds)
        self.drive_service = build('drive', 'v3', credentials=self.creds)
        
        console.print("✅ Google Docs authenticated", style="green")
    
    def create_document(self, title: str, content: str = "") -> Dict:
        """
        Create a new Google Doc.
        
        Args:
            title: Document title
            content: Initial content (optional)
            
        Returns:
            Dictionary with doc_id, title, and link
        """
        try:
            console.print(f"\n📄 Creating document: {title}", style="bold blue")
            
            # Create document
            doc = self.docs_service.documents().create(body={'title': title}).execute()
            doc_id = doc.get('documentId')
            
            console.print(f"✅ Document created: {doc_id}", style="green")
            
            # Add content if provided
            if content:
                self.append_to_document(doc_id, content)
            
            # Get shareable link
            link = f"https://docs.google.com/document/d/{doc_id}/edit"
            
            return {
                "success": True,
                "doc_id": doc_id,
                "title": title,
                "link": link
            }
        
        except HttpError as e:
            console.print(f"❌ Error creating document: {str(e)}", style="bold red")
            return {
                "success": False,
                "error": str(e)
            }
    
    def append_to_document(self, doc_id: str, content: str) -> bool:
        """
        Append content to existing document.
        
        Args:
            doc_id: Document ID
            content: Content to append
            
        Returns:
            True if successful
        """
        try:
            console.print(f"📝 Appending content to document: {doc_id}", style="dim")
            
            # Get current document to find end index
            doc = self.docs_service.documents().get(documentId=doc_id).execute()
            end_index = doc.get('body').get('content')[-1].get('endIndex') - 1
            
            # Prepare requests
            requests = [
                {
                    'insertText': {
                        'location': {
                            'index': end_index,
                        },
                        'text': content
                    }
                }
            ]
            
            # Execute batch update
            self.docs_service.documents().batchUpdate(
                documentId=doc_id,
                body={'requests': requests}
            ).execute()
            
            console.print("✅ Content appended", style="green")
            return True
        
        except HttpError as e:
            console.print(f"❌ Error appending content: {str(e)}", style="bold red")
            return False
    
    def format_document(self, doc_id: str, title: str, sections: List[Dict]) -> bool:
        """
        Format document with title and sections.
        
        Args:
            doc_id: Document ID
            title: Document title
            sections: List of sections with 'heading' and 'content'
            
        Returns:
            True if successful
        """
        try:
            console.print(f"🎨 Formatting document: {doc_id}", style="dim")
            
            # Build content
            full_content = f"{title}\n\n"
            for section in sections:
                full_content += f"{section.get('heading', '')}\n"
                full_content += f"{section.get('content', '')}\n\n"
            
            # Clear existing content and add new
            requests = [
                {
                    'deleteContentRange': {
                        'range': {
                            'startIndex': 1,
                            'endIndex': 2
                        }
                    }
                },
                {
                    'insertText': {
                        'location': {'index': 1},
                        'text': full_content
                    }
                }
            ]
            
            self.docs_service.documents().batchUpdate(
                documentId=doc_id,
                body={'requests': requests}
            ).execute()
            
            console.print("✅ Document formatted", style="green")
            return True
        
        except HttpError as e:
            console.print(f"❌ Error formatting document: {str(e)}", style="bold red")
            return False
    
    def share_document(self, doc_id: str, email: str, role: str = "reader") -> bool:
        """
        Share document with someone.
        
        Args:
            doc_id: Document ID
            email: Email address to share with
            role: 'reader', 'writer', or 'commenter'
            
        Returns:
            True if successful
        """
        try:
            console.print(f"🔗 Sharing document with: {email}", style="dim")
            
            permission = {
                'type': 'user',
                'role': role,
                'emailAddress': email
            }
            
            self.drive_service.permissions().create(
                fileId=doc_id,
                body=permission,
                sendNotificationEmail=True
            ).execute()
            
            console.print(f"✅ Document shared with {email}", style="green")
            return True
        
        except HttpError as e:
            console.print(f"❌ Error sharing document: {str(e)}", style="bold red")
            return False
    
    def get_document_link(self, doc_id: str) -> str:
        """Get shareable link for document."""
        return f"https://docs.google.com/document/d/{doc_id}/edit"
