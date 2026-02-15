# Omi Executive Assistant 🤖

An AI-powered executive assistant that integrates with [Omi](https://omi.me) to provide real-time voice-activated task automation. Built for the Omi Hackathon.

## Features ✨

- **Real-time Transcript Processing**: Processes Omi voice transcripts in real-time
- **Multi-step Workflows**: Executes complex sequential actions (e.g., "research X and create a doc")
- **Phone Calls**: Trigger calls via Vapi voice agent
- **Web Research**: Search and summarize topics using SearchApi
- **Google Workspace Integration**: 
  - Create and share Google Docs
  - Schedule calendar events
  - Create Gmail drafts
- **Task Management**: Store commitments and retrieve day summaries
- **React Dashboard**: Beautiful frontend to monitor conversations and actions

## Architecture 🏗️

- **Backend**: FastAPI + Python
- **Frontend**: React
- **AI**: OpenAI GPT-4 with function calling
- **Voice**: Vapi for phone calls
- **Storage**: Supabase
- **Integrations**: Omi API, Google Workspace, SearchApi

## Setup 🚀

### Prerequisites

- Python 3.8+
- Node.js 16+
- Omi account and API key
- Google Cloud project with OAuth credentials
- Supabase account
- Vapi account
- SearchApi key

### Installation

1. Clone the repository:
```bash
git clone https://github.com/Piyush-sahoo/omi-hackathon.git
cd omi-hackathon
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Install frontend dependencies:
```bash
cd frontend
npm install
cd ..
```

4. Create `.env` file with your API keys:
```env
OMI_API_KEY=your_omi_api_key
OPENAI_API_KEY=your_openai_api_key
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
VAPI_API_KEY=your_vapi_api_key
VAPI_ASSISTANT_ID=your_vapi_assistant_id
VAPI_PHONE_ID=your_vapi_phone_id
SEARCHAPI_KEY=your_searchapi_key
```

5. Set up Google OAuth:
   - Download `credentials.json` from Google Cloud Console
   - Run authentication: `python gmail_auth_manual.py`

6. Set up Supabase:
   - Run the SQL schema: `supabase_schema.sql`

### Running the Application

1. Start the backend:
```bash
python main.py
```

2. Start the frontend (in a new terminal):
```bash
cd frontend
npm start
```

3. Configure Omi webhook:
   - Set webhook URL to: `https://your-ngrok-url/omi-webhook`

## Usage 💬

Talk to Omi naturally:

- "Call me and tell me about my day"
- "Research the Indian flag and create a Google Doc"
- "Schedule a meeting for tomorrow at 3pm"
- "Send an email to john@example.com about the project"
- "What did I do today?"

## Project Structure 📁

```
.
├── main.py                 # FastAPI server
├── agent_tools.py          # OpenAI function calling tools
├── omi_client.py          # Omi API client
├── gmail_service.py       # Gmail integration
├── google_docs_service.py # Google Docs integration
├── google_calendar_service.py # Calendar integration
├── vapi_service.py        # Vapi phone calls
├── research_service.py    # Web research
├── supabase_service.py    # Database
├── transcript_buffer.py   # Real-time buffering
├── frontend/              # React dashboard
└── .kiro/specs/          # Feature specifications
```

## Demo 🎥

[Add demo video/screenshots here]

## Contributing 🤝

This project was built for the Omi Hackathon. Feel free to fork and extend!

## License 📄

MIT

## Author 👨‍💻

Piyush Sahoo - [GitHub](https://github.com/Piyush-sahoo)
