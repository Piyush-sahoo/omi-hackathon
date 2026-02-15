# Advanced Features Plan - Multi-Step Agentic Workflows

## Overview
Extend the Omi Executive Assistant to handle complex multi-step workflows like:
- "Research topic X, add findings to Google Docs, create proposal draft, schedule meeting"
- "Analyze my day, create summary document, email it to my team"
- "Find information about Y, create presentation outline, schedule review call"

## Required Integrations

### 1. Google Docs Integration
**Purpose**: Create and edit documents programmatically

**Setup**:
- Use Google Docs API
- Same OAuth flow as Gmail
- Scopes needed: `https://www.googleapis.com/auth/documents`

**Capabilities**:
- Create new document
- Add text/content to document
- Format document (headings, bullets, etc.)
- Share document with specific people
- Get document link

**Implementation**:
```python
class GoogleDocsService:
    def create_document(self, title: str, content: str) -> str:
        """Create a new Google Doc and return its ID"""
        
    def append_to_document(self, doc_id: str, content: str):
        """Add content to existing document"""
        
    def format_document(self, doc_id: str, formatting: dict):
        """Apply formatting to document"""
        
    def share_document(self, doc_id: str, email: str, role: str):
        """Share document with someone"""
```

### 2. Google Calendar Integration
**Purpose**: Schedule events and meetings

**Setup**:
- Use Google Calendar API
- OAuth scope: `https://www.googleapis.com/auth/calendar`

**Capabilities**:
- Create calendar event
- Add attendees
- Set reminders
- Get available time slots
- Update/cancel events

**Implementation**:
```python
class GoogleCalendarService:
    def create_event(self, title: str, start_time: str, duration: int, attendees: List[str]) -> str:
        """Create calendar event and return event ID"""
        
    def find_available_slots(self, date: str, duration: int) -> List[str]:
        """Find available time slots"""
        
    def add_attendees(self, event_id: str, attendees: List[str]):
        """Add people to event"""
```

### 3. Web Research Integration
**Purpose**: Search web and gather information

**Options**:
- **Option A**: Use existing web search tools (Tavily, Perplexity API)
- **Option B**: Use OpenAI with browsing capability
- **Option C**: Use SerpAPI + web scraping

**Implementation**:
```python
class ResearchService:
    def search_web(self, query: str, num_results: int = 5) -> List[Dict]:
        """Search web and return results"""
        
    def summarize_research(self, query: str) -> str:
        """Research topic and return summary"""
        
    def deep_research(self, topic: str, questions: List[str]) -> Dict:
        """Conduct deep research on topic"""
```

### 4. Multi-Step Workflow Orchestrator
**Purpose**: Execute complex workflows step-by-step

**Key Features**:
- Parse complex requests into steps
- Execute steps in sequence
- Handle dependencies (step 2 needs output from step 1)
- Error handling and retry logic
- Progress tracking

**Implementation**:
```python
class WorkflowOrchestrator:
    def parse_workflow(self, request: str) -> List[WorkflowStep]:
        """Parse user request into workflow steps"""
        
    def execute_workflow(self, steps: List[WorkflowStep]) -> WorkflowResult:
        """Execute steps in sequence"""
        
    def track_progress(self, workflow_id: str) -> Dict:
        """Get workflow execution status"""
```

## New Agent Tools (Function Calling)

Add these tools to `agent_tools.py`:

### 1. Research Tools
```python
{
    "name": "research_topic",
    "description": "Research a topic on the web and return summary",
    "parameters": {
        "topic": "string - Topic to research",
        "depth": "string - 'quick' or 'deep'"
    }
}
```

### 2. Google Docs Tools
```python
{
    "name": "create_google_doc",
    "description": "Create a new Google Doc with content",
    "parameters": {
        "title": "string - Document title",
        "content": "string - Document content",
        "share_with": "array - Email addresses to share with"
    }
}

{
    "name": "append_to_google_doc",
    "description": "Add content to existing Google Doc",
    "parameters": {
        "doc_id": "string - Document ID",
        "content": "string - Content to append"
    }
}
```

### 3. Calendar Tools
```python
{
    "name": "schedule_event",
    "description": "Schedule a calendar event",
    "parameters": {
        "title": "string - Event title",
        "date": "string - Date (YYYY-MM-DD)",
        "time": "string - Time (HH:MM)",
        "duration": "number - Duration in minutes",
        "attendees": "array - Email addresses of attendees",
        "description": "string - Event description"
    }
}

{
    "name": "find_meeting_time",
    "description": "Find available time slots for meeting",
    "parameters": {
        "date": "string - Preferred date",
        "duration": "number - Meeting duration in minutes",
        "attendees": "array - Email addresses to check availability"
    }
}
```

### 4. Workflow Tools
```python
{
    "name": "create_workflow",
    "description": "Create a multi-step workflow to execute later",
    "parameters": {
        "steps": "array - List of steps to execute",
        "schedule": "string - When to execute (now, later, specific time)"
    }
}
```

## Example Workflows

### Workflow 1: Research → Document → Email
**User says**: "Research AI trends in 2024, create a Google Doc with findings, and email the doc to my boss"

**Steps**:
1. `research_topic(topic="AI trends in 2024", depth="deep")`
2. `create_google_doc(title="AI Trends 2024 Research", content=<research_results>)`
3. `create_gmail_draft(recipient="boss@company.com", subject="AI Trends Research", body="Please find the research document: <doc_link>")`

### Workflow 2: Research → Document → Schedule
**User says**: "Research competitor pricing, add to Google Docs, and schedule a meeting to discuss"

**Steps**:
1. `research_topic(topic="competitor pricing", depth="deep")`
2. `create_google_doc(title="Competitor Pricing Analysis", content=<research_results>, share_with=["team@company.com"])`
3. `find_meeting_time(date="tomorrow", duration=30, attendees=["team@company.com"])`
4. `schedule_event(title="Pricing Discussion", time=<available_slot>, attendees=["team@company.com"])`

### Workflow 3: Day Summary → Document → Call
**User says**: "Create my day summary, add it to Google Docs, and call me to review"

**Steps**:
1. `get_day_summary()`
2. `create_google_doc(title="Daily Summary - <date>", content=<summary>)`
3. `trigger_vapi_call(person_name="User", phone_number="+919148227303", message="Your day summary is ready: <doc_link>")`

## Implementation Plan

### Phase 1: Google Workspace Integration (2-3 hours)
- [ ] Set up Google Docs API credentials
- [ ] Implement GoogleDocsService
- [ ] Set up Google Calendar API credentials
- [ ] Implement GoogleCalendarService
- [ ] Add OAuth flow for both services
- [ ] Test document creation and calendar events

### Phase 2: Research Integration (1-2 hours)
- [ ] Choose research API (Tavily recommended)
- [ ] Implement ResearchService
- [ ] Add web search capability
- [ ] Add summarization
- [ ] Test research quality

### Phase 3: Agent Tools Expansion (1-2 hours)
- [ ] Add research tools to AGENT_TOOLS
- [ ] Add Google Docs tools to AGENT_TOOLS
- [ ] Add Calendar tools to AGENT_TOOLS
- [ ] Update agent system prompt
- [ ] Test function calling with new tools

### Phase 4: Workflow Orchestration (2-3 hours)
- [ ] Implement WorkflowOrchestrator
- [ ] Add workflow parsing logic
- [ ] Add step execution with dependencies
- [ ] Add progress tracking
- [ ] Store workflows in Supabase
- [ ] Test complex multi-step workflows

### Phase 5: Testing & Refinement (1-2 hours)
- [ ] Test all example workflows
- [ ] Handle edge cases
- [ ] Add error recovery
- [ ] Optimize GPT-4 prompts
- [ ] Document usage

## Database Schema Updates

Add workflow tracking table:

```sql
create table if not exists workflows (
  id uuid default gen_random_uuid() primary key,
  user_id text,
  description text not null,
  steps jsonb not null,
  status text default 'pending' check (status in ('pending', 'running', 'completed', 'failed')),
  current_step int default 0,
  results jsonb,
  created_at timestamp default now(),
  completed_at timestamp
);

create index idx_workflows_status on workflows(status);
create index idx_workflows_user on workflows(user_id);
```

## API Keys Needed

1. **Google Cloud Console**:
   - Enable Google Docs API
   - Enable Google Calendar API
   - Add OAuth scopes
   - Download credentials

2. **Research API** (choose one):
   - Tavily API key (recommended): https://tavily.com
   - Perplexity API key: https://perplexity.ai
   - SerpAPI key: https://serpapi.com

3. **Environment Variables**:
```env
# Google Workspace
GOOGLE_DOCS_CREDENTIALS=path/to/credentials.json
GOOGLE_CALENDAR_CREDENTIALS=path/to/credentials.json

# Research
TAVILY_API_KEY=your_tavily_key
# OR
PERPLEXITY_API_KEY=your_perplexity_key
```

## Cost Estimates

- **GPT-4 API**: ~$0.03 per workflow (with function calling)
- **Tavily Research**: ~$0.01 per search
- **Google APIs**: Free (within quotas)
- **Total per workflow**: ~$0.04-0.05

For 100 workflows/day: ~$4-5/day = ~$120-150/month

## Benefits

1. **Powerful Automation**: Handle complex multi-step tasks
2. **Time Saving**: Automate research, documentation, scheduling
3. **Seamless Integration**: All Google Workspace tools connected
4. **Intelligent Orchestration**: GPT-4 decides optimal workflow
5. **Scalable**: Easy to add more tools and integrations

## Next Steps

1. **Decide on research API** (I recommend Tavily)
2. **Set up Google Cloud Console** for Docs + Calendar
3. **Start with Phase 1** (Google Workspace integration)
4. **Test incrementally** after each phase
5. **Expand gradually** based on usage patterns

Would you like me to start implementing this? We can begin with Phase 1 (Google Docs + Calendar integration).
