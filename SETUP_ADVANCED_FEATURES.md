# Setup Guide - Advanced Features

## What's New

Your Omi assistant now has:
- 🔍 **Web Research** (SearchApi)
- 📄 **Google Docs** creation
- 📅 **Google Calendar** scheduling
- 🤖 **Multi-step workflows**

## Setup Steps

### 1. Install Dependencies (Already Done!)

All required packages are in `requirements.txt`. Already installed in your venv.

### 2. Configure SearchApi (Already Done!)

Your SearchApi key is already in `.env`:
```
SEARCHAPI_KEY=ReJnCfBBBSdVUR2QvpwUiYy8
```

You have 100 free searches available.

### 3. Set Up Google Cloud Console

**Enable APIs**:
1. Go to: https://console.cloud.google.com
2. Select your project (or create new one)
3. Enable these APIs:
   - Google Docs API
   - Google Calendar API
   - Google Drive API (for sharing docs)

**Create OAuth Credentials**:
1. Go to: APIs & Services → Credentials
2. Click "Create Credentials" → "OAuth client ID"
3. Application type: "Desktop app"
4. Name it: "Omi Executive Assistant"
5. Download the JSON file
6. Save it as `credentials.json` in your project root

**Add OAuth Scopes**:
1. Go to: APIs & Services → OAuth consent screen
2. Add these scopes:
   - `https://www.googleapis.com/auth/documents`
   - `https://www.googleapis.com/auth/calendar`
   - `https://www.googleapis.com/auth/drive.file`

### 4. First Run - OAuth Flow

When you first use Google Docs or Calendar:
1. Server will open browser for OAuth
2. Sign in with your Google account
3. Grant permissions
4. Tokens saved automatically (`docs_token.pickle`, `calendar_token.pickle`)

### 5. Test the Features

Restart your server:
```cmd
python main.py
```

## Example Commands

### Research + Document
Say to Omi:
> "Research AI trends in 2024 and create a Google Doc with the findings"

**What happens**:
1. Searches web for "AI trends in 2024"
2. GPT-4 summarizes findings
3. Creates Google Doc with summary
4. Returns doc link

### Research + Document + Email
> "Research competitor pricing, add to Google Docs, and email the doc to my boss at boss@company.com"

**What happens**:
1. Researches competitor pricing
2. Creates Google Doc
3. Creates Gmail draft with doc link

### Research + Document + Meeting
> "Research market analysis, create a doc, and schedule a team meeting for tomorrow at 2 PM"

**What happens**:
1. Researches market analysis
2. Creates Google Doc
3. Finds available time slot
4. Schedules calendar event
5. Invites attendees

### Day Summary + Document + Call
> "Create my day summary, add it to Google Docs, and call me to review"

**What happens**:
1. Fetches Omi memories
2. Creates summary document
3. Calls you with doc link

## File Structure

```
your-project/
├── credentials.json          # Google OAuth credentials (you need to add this)
├── docs_token.pickle         # Auto-generated after first OAuth
├── calendar_token.pickle     # Auto-generated after first OAuth
├── research_service.py       # ✅ Created
├── google_docs_service.py    # ✅ Created
├── google_calendar_service.py # ✅ Created
├── agent_tools.py            # ✅ Updated with new tools
├── main.py                   # ✅ Updated with new services
└── .env                      # ✅ Updated with SearchApi key
```

## Troubleshooting

### "Google Docs credentials not found"
- Download `credentials.json` from Google Cloud Console
- Place it in project root

### "OAuth redirect URI mismatch"
- In Google Cloud Console → Credentials
- Edit your OAuth client
- Add redirect URI: `http://localhost:8000/`

### "SearchApi quota exceeded"
- You have 100 free searches
- Upgrade plan at: https://www.searchapi.io/pricing
- Or use cached results

### "Calendar event creation failed"
- Check time format: ISO 8601 (YYYY-MM-DDTHH:MM:SS)
- Ensure timezone is correct
- Verify attendee emails are valid

## API Costs

- **SearchApi**: 100 free searches, then $0.01/search
- **OpenAI GPT-4**: ~$0.03 per workflow
- **Google APIs**: Free (within quotas)

**Total per workflow**: ~$0.04-0.05

## Next Steps

1. Download `credentials.json` from Google Cloud Console
2. Place it in project root
3. Restart server: `python main.py`
4. Test with: "Research Python best practices and create a Google Doc"
5. OAuth flow will open browser automatically

## Security Notes

- `credentials.json` contains OAuth client secrets
- `*_token.pickle` files contain access tokens
- Add to `.gitignore`:
  ```
  credentials.json
  *_token.pickle
  ```

- Never commit these files to version control!
