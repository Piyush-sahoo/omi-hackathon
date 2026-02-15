"""
Standalone Gmail authentication script.
Run this to authenticate Gmail separately from the main app.
"""
import os
from dotenv import load_dotenv
from gmail_service import GmailService

load_dotenv()

print("=" * 60)
print("Gmail Authentication")
print("=" * 60)
print("\nThis will open a browser window for Gmail authentication.")
print("Make sure you have configured the redirect URI in Google Cloud Console:")
print("  - Go to: https://console.cloud.google.com/apis/credentials")
print("  - Edit your OAuth 2.0 Client ID")
print("  - Add redirect URI: http://localhost:8000/oauth2callback")
print("\nPress Enter to continue or Ctrl+C to cancel...")
input()

try:
    print("\n🔐 Starting Gmail authentication...")
    gmail_service = GmailService()
    print("\n✅ Gmail authenticated successfully!")
    print("✅ Token saved to token.json")
    print("\nYou can now restart main.py and Gmail will work.")
except Exception as e:
    print(f"\n❌ Authentication failed: {str(e)}")
    print("\nTroubleshooting:")
    print("1. Check that GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET are set in .env")
    print("2. Verify redirect URI is configured in Google Cloud Console")
    print("3. Make sure port 8000 is not in use")
