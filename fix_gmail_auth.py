"""
Fixed Gmail authentication script that handles CSRF properly.
"""
import os
import pickle
from dotenv import load_dotenv
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

load_dotenv()

SCOPES = ['https://www.googleapis.com/auth/gmail.compose']

print("=" * 60)
print("Gmail Authentication (Fixed)")
print("=" * 60)

# Delete old token if exists
if os.path.exists('token.json'):
    os.remove('token.json')
    print("✓ Removed old token")

if os.path.exists('gmail_token.pickle'):
    os.remove('gmail_token.pickle')
    print("✓ Removed old pickle token")

print("\nStarting fresh authentication...")
print("A browser window will open. Please:")
print("1. Select your Google account")
print("2. Click 'Allow' to grant Gmail access")
print("3. Wait for the success message")
print("\nPress Enter to continue...")
input()

try:
    # Use credentials.json
    if not os.path.exists('credentials.json'):
        print("❌ credentials.json not found!")
        print("Please make sure credentials.json is in the current directory")
        exit(1)
    
    print("\n🔐 Opening browser for authentication...")
    
    # Create flow with explicit redirect URI
    flow = InstalledAppFlow.from_client_secrets_file(
        'credentials.json',
        SCOPES,
        redirect_uri='http://localhost:8000/'
    )
    
    # Run local server - this will handle the OAuth callback
    creds = flow.run_local_server(
        port=8000,
        success_message='Authentication successful! You can close this window.',
        open_browser=True
    )
    
    # Save credentials
    with open('token.json', 'w') as token:
        token.write(creds.to_json())
    
    # Also save as pickle for backup
    with open('gmail_token.pickle', 'wb') as token:
        pickle.dump(creds, token)
    
    print("\n✅ Gmail authenticated successfully!")
    print("✅ Token saved to token.json")
    print("\nTesting Gmail API...")
    
    # Test the credentials
    service = build('gmail', 'v1', credentials=creds)
    profile = service.users().getProfile(userId='me').execute()
    print(f"✅ Connected to Gmail: {profile.get('emailAddress')}")
    
    print("\n🎉 All done! You can now restart main.py")
    
except Exception as e:
    print(f"\n❌ Authentication failed: {str(e)}")
    print("\nTroubleshooting:")
    print("1. Make sure no other process is using port 8000")
    print("2. Try closing all browser windows and run again")
    print("3. Check that credentials.json has the correct redirect URI")
    print("4. Wait a few minutes for Google Cloud Console changes to take effect")
