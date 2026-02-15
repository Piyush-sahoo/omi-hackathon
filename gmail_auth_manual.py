"""
Manual Gmail authentication with extended timeout.
"""
import os
import json
from dotenv import load_dotenv
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import socket
from urllib.parse import urlparse, parse_qs
import webbrowser

load_dotenv()

SCOPES = ['https://www.googleapis.com/auth/gmail.compose']

print("=" * 60)
print("Gmail Authentication (Manual Method)")
print("=" * 60)

# Delete old tokens
for token_file in ['token.json', 'gmail_token.pickle']:
    if os.path.exists(token_file):
        os.remove(token_file)
        print(f"✓ Removed old {token_file}")

if not os.path.exists('credentials.json'):
    print("❌ credentials.json not found!")
    exit(1)

print("\n🔐 Starting authentication server...")
print("⏰ You have 5 MINUTES to complete authentication")
print("\nSteps:")
print("1. Browser will open automatically")
print("2. Choose your Google account")
print("3. Click 'Allow' to grant Gmail access")
print("4. Wait for success message")
print("\nPress Enter to start...")
input()

try:
    # Create flow
    flow = InstalledAppFlow.from_client_secrets_file(
        'credentials.json',
        SCOPES,
        redirect_uri='http://localhost:8000/'
    )
    
    # Run with extended timeout (5 minutes)
    print("\n🌐 Opening browser...")
    print("⏳ Waiting for you to complete authentication...")
    print("(Server will wait up to 5 minutes)\n")
    
    creds = flow.run_local_server(
        port=8000,
        success_message='✅ Authentication successful! You can close this window and return to the terminal.',
        open_browser=True,
        timeout_seconds=300  # 5 minutes timeout
    )
    
    # Save credentials
    with open('token.json', 'w') as token:
        token.write(creds.to_json())
    
    print("\n✅ Gmail authenticated successfully!")
    print("✅ Token saved to token.json")
    
    # Test connection
    print("\n🧪 Testing Gmail API...")
    service = build('gmail', 'v1', credentials=creds)
    profile = service.users().getProfile(userId='me').execute()
    print(f"✅ Connected to Gmail: {profile.get('emailAddress')}")
    
    print("\n🎉 All done! Restart main.py to use Gmail")
    
except socket.timeout:
    print("\n⏰ Timeout! You took too long to authenticate.")
    print("Please run the script again and complete authentication faster.")
except Exception as e:
    print(f"\n❌ Error: {str(e)}")
    
    if "mismatching_state" in str(e):
        print("\n🔧 CSRF Error Fix:")
        print("This happens when the browser is too slow. Try:")
        print("1. Close ALL browser windows")
        print("2. Run this script again")
        print("3. Complete authentication within 30 seconds")
        print("4. Don't switch tabs or windows during auth")
