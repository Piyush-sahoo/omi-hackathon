# Omi Executive Assistant Dashboard

Beautiful React frontend for monitoring Omi conversations and actions in real-time.

## Features

### 3 Main Sections:

1. **💬 Conversation History**
   - Shows all your conversations with Omi
   - Real-time transcript updates
   - Conversation summaries

2. **🎯 Your Actions** (NEW!)
   - Extracts YOUR intents from transcripts
   - Shows what you asked Omi to do
   - Examples: "Call me", "Research X", "Create doc", etc.

3. **⚡ Omi Actions**
   - Shows what Omi actually did
   - Success/failure status for each action
   - Detailed input/output for debugging

4. **📊 System Information**
   - Today's summary from Omi
   - Available tools (8 tools)
   - System status (all services)

## Setup

### 1. Install Dependencies

```bash
cd frontend
npm install
```

### 2. Start Backend (if not running)

```bash
cd ..
python main.py
```

Backend should be running on `http://localhost:8000`

### 3. Start Frontend

```bash
npm start
```

Frontend will open at `http://localhost:3000`

## How It Works

1. **Real-time Updates**: Dashboard refreshes every 5 seconds
2. **Intent Extraction**: Automatically detects your actions from transcripts
3. **Action Tracking**: Shows all Omi actions with success/failure status
4. **Beautiful UI**: Gradient backgrounds, smooth animations, responsive design

## API Endpoints Used

- `GET /api/conversations` - Conversation history
- `GET /api/user-intents` - Your extracted actions
- `GET /api/actions` - Omi's actions
- `GET /api/summary` - Day summary
- `GET /api/tools` - Available tools

## Customization

Edit `src/App.css` to customize colors, spacing, and animations.

## Troubleshooting

**CORS Error?**
- Make sure backend has CORS enabled (already configured in main.py)

**No data showing?**
- Check backend is running on port 8000
- Check browser console for errors
- Verify API endpoints are accessible

**Slow updates?**
- Adjust refresh interval in App.js (currently 5 seconds)
