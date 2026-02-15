# Design Document: Omi Autonomous Executive Assistant

## Overview

The Omi Autonomous Executive Assistant is a FastAPI-based backend service that receives structured commitment data from Omi app webhooks, automatically creates Gmail drafts for promised emails, stores commitments in Supabase, and triggers nightly Vapi voice agent calls to summarize pending tasks. The system is designed for rapid hackathon development with a 2-hour implementation timeline.

The architecture follows a webhook-driven pattern where Omi sends extracted JSON to our backend, which then orchestrates Gmail draft creation and database storage. A scheduled job queries pending commitments and triggers Vapi to make an AI voice call summary.

## Architecture

### System Components

```
┌─────────────┐
│   Omi App   │ (You set up webhook)
│  (Webhook)  │
└──────┬──────┘
       │ POST /omi-webhook
       │ Memory ID
       ▼
┌─────────────────────────────────────┐
│      FastAPI Backend (YOU CODE)     │
│                                     │
│  ┌──────────────────────────────┐  │
│  │  Webhook Handler             │  │
│  │  - Receive memory_id         │  │
│  │  - Fetch via Omi SDK         │  │
│  └────┬─────────────────────────┘  │
│       │                             │
│       ▼                             │
│  ┌──────────────────────────────┐  │
│  │  Omi SDK Client              │  │
│  │  - Get memory details        │  │
│  │  - Extract transcript        │  │
│  │  - Get structured data       │  │
│  └────┬─────────────────────────┘  │
│       │                             │
│       ▼                             │
│  ┌──────────────────────────────┐  │
│  │  Extractor (OpenAI)          │  │
│  │  - Parse transcript          │  │
│  │  - Extract commitments       │  │
│  │  - Identify emails/tasks     │  │
│  └────┬─────────────────────────┘  │
│       │                             │
│       ├──────────┬─────────────┐   │
│       ▼          ▼             ▼   │
│  ┌────────┐ ┌────────┐  ┌─────────┐│
│  │ Gmail  │ │Supabase│  │  Vapi   ││
│  │Service │ │Service │  │ Service ││
│  └────────┘ └────────┘  └─────────┘│
└─────────────────────────────────────┘
       │           │             │
       ▼           ▼             ▼
┌──────────┐ ┌──────────┐ ┌──────────┐
│  Gmail   │ │ Supabase │ │   Vapi   │
│   API    │ │Postgres  │ │Voice Agent│
└──────────┘ └──────────┘ └──────────┘
```

### Data Flow

1. **Webhook Trigger**: User speaks → Omi processes → Webhook fires with memory_id
2. **Memory Retrieval**: Backend receives memory_id → Fetch full memory via Omi SDK
3. **Extraction**: Parse transcript with OpenAI → Extract commitments/emails/tasks
4. **Email Draft Creation**: If email commitment exists → Create Gmail draft → Store draft ID
5. **Database Storage**: Store all commitments in Supabase with metadata
6. **Nightly Summary**: Cron job (9 PM) → Query pending tasks → Trigger Vapi call

## Components and Interfaces

### 1. Main Application (`main.py`)

**Purpose**: FastAPI application entry point with webhook endpoint and startup configuration.

**Interface**:
```python
# FastAPI app initialization
app = FastAPI(title="Omi Executive Assistant")

# Webhook endpoint - receives memory_id from Omi
@app.post("/omi-webhook")
async def handle_omi_webhook(memory_id: str) -> dict

# Health check
@app.get("/health")
async def health_check() -> dict

# OAuth callback for Gmail
@app.get("/oauth2callback")
async def oauth_callback(code: str) -> dict

# Manual trigger for nightly summary (testing)
@app.post("/trigger-summary")
async def trigger_nightly_summary() -> dict
```

**Responsibilities**:
- Load environment variables from .env
- Initialize FastAPI app with CORS middleware
- Initialize Omi SDK client with API key
- Register webhook endpoint
- Handle OAuth flow for Gmail authentication
- Provide manual trigger for testing nightly summary

### 2. Omi SDK Client (`omi_client.py`)

**Purpose**: Interact with Omi API to fetch memory details and transcripts.

**Interface**:
```python
from omi import Omi

class OmiClient:
    def __init__(self, api_key: str):
        """Initialize Omi SDK client"""
        self.client = Omi(api_key=api_key)
    
    async def get_memory(self, memory_id: str) -> dict:
        """
        Fetch memory details by ID.
        
        Args:
            memory_id: Omi memory identifier
            
        Returns:
            Memory object with transcript and metadata
        """
        pass
    
    async def get_transcript(self, memory_id: str) -> str:
        """
        Extract transcript text from memory.
        
        Args:
            memory_id: Omi memory identifier
            
        Returns:
            Full transcript text
        """
        pass
    
    async def list_recent_memories(self, limit: int = 10) -> List[dict]:
        """
        Fetch recent memories for polling/testing.
        
        Returns:
            List of recent memory objects
        """
        pass
```

**Implementation Details**:
- Use official Omi Python SDK
- Handle API authentication with API key
- Parse memory response to extract transcript
- Handle rate limiting and API errors
- Cache memory data to avoid redundant API calls

### 3. Extractor (`extractor.py`)

**Purpose**: Use OpenAI to extract commitments, emails, and tasks from transcripts.

**Interface**:
```python
class CommitmentExtractor:
    def __init__(self, openai_api_key: str):
        """Initialize OpenAI client"""
        pass
    
    async def extract_from_transcript(
        self,
        transcript: str
    ) -> ExtractedData:
        """
        Extract structured data from transcript using OpenAI.
        
        Args:
            transcript: Raw transcript text from Omi
            
        Returns:
            ExtractedData with commitments, emails, tasks
        """
        pass
    
    def _build_extraction_prompt(self, transcript: str) -> str:
        """
        Build prompt for OpenAI extraction.
        
        Returns system + user prompt for structured extraction.
        """
        pass
```

**Extraction Prompt**:
```python
SYSTEM_PROMPT = """You are an executive assistant AI. From the transcript, extract:
- Commitments made (with deadlines)
- Emails promised (recipient, subject, summary)
- Research tasks
- Related persons

Return STRICT JSON:
{
  "commitments": [
    {
      "task": "",
      "deadline": "",
      "related_person": "",
      "confidence": "strong/weak"
    }
  ],
  "emails_to_draft": [
    {
      "recipient": "",
      "subject": "",
      "summary": ""
    }
  ],
  "research_tasks": [],
  "notes": ""
}
"""
```

**Implementation Details**:
- Use OpenAI gpt-4o-mini for cost efficiency
- Use JSON mode for structured output
- Parse response into Pydantic models
- Handle extraction failures gracefully
- Assign confidence levels based on language certainty

### 4. Webhook Handler (`webhook_handler.py`)

**Purpose**: Process incoming Omi webhook and orchestrate downstream actions.

**Interface**:
```python
async def process_omi_webhook(memory_id: str) -> ProcessingResult:
    """
    Process Omi webhook with memory ID.
    
    Steps:
    1. Fetch memory from Omi SDK
    2. Extract transcript
    3. Use OpenAI to extract commitments
    4. Create Gmail drafts for emails
    5. Store commitments in Supabase
    
    Args:
        memory_id: Omi memory identifier
        
    Returns:
        ProcessingResult with status and created resources
    """
    pass

class ProcessingResult:
    success: bool
    memory_id: str
    commitments_stored: int
    drafts_created: int
    errors: List[str]
```

**Logic**:
1. Validate memory_id format
2. Fetch memory via Omi SDK
3. Extract transcript text
4. Call OpenAI extractor
5. For each email task: call Gmail service to create draft
6. For each commitment: call Supabase service to store
7. Return summary of actions taken

### 3. Gmail Service (`gmail_service.py`)

**Purpose**: Interact with Gmail API to create draft emails.

**Interface**:
```python
class GmailService:
    def __init__(self, credentials_path: str):
        """Initialize with OAuth credentials"""
        pass
    
    async def create_draft(
        self,
        recipient: str,
        subject: str,
        body: str
    ) -> str:
        """
        Create Gmail draft.
        
        Args:
            recipient: Email address
            subject: Email subject line
            body: Email body content
            
        Returns:
            Draft ID from Gmail API
        """
        pass
    
    def authenticate(self) -> bool:
        """Handle OAuth flow and store refresh token"""
        pass
```

**Implementation Details**:
- Use `google-auth` and `google-api-python-client` libraries
- Store refresh token in .env or local file after first OAuth
- Create draft using Gmail API `users.drafts.create` endpoint
- Format email body with professional template
- Handle authentication errors gracefully

### 4. Supabase Service (`supabase_service.py`)

**Purpose**: Store and retrieve commitments from Supabase database.

**Interface**:
```python
class SupabaseService:
    def __init__(self, url: str, key: str):
        """Initialize Supabase client"""
        pass
    
    async def store_commitment(
        self,
        task: str,
        deadline: str,
        related_person: str,
        confidence: str,
        gmail_draft_id: Optional[str] = None
    ) -> str:
        """
        Store commitment in tasks table.
        
        Returns:
            UUID of created record
        """
        pass
    
    async def get_pending_commitments(self) -> List[dict]:
        """
        Retrieve all pending commitments.
        
        Returns:
            List of commitment records with status='pending'
        """
        pass
    
    async def update_commitment_status(
        self,
        commitment_id: str,
        status: str
    ) -> bool:
        """Update commitment status (pending/completed/cancelled)"""
        pass
```

**Schema** (Friend creates this):
```sql
create table tasks (
  id uuid default gen_random_uuid() primary key,
  task text,
  deadline text,
  related_person text,
  confidence text,
  status text default 'pending',
  gmail_draft_id text,
  created_at timestamp default now()
);
```

### 5. Vapi Service (`vapi_service.py`)

**Purpose**: Trigger Vapi voice agent to make phone calls with commitment summaries.

**Interface**:
```python
class VapiService:
    def __init__(self, api_key: str, assistant_id: str, phone_id: str):
        """Initialize Vapi client"""
        pass
    
    async def trigger_call(
        self,
        phone_number: str,
        summary_text: str
    ) -> str:
        """
        Trigger Vapi voice agent call.
        
        Args:
            phone_number: User's phone number
            summary_text: Formatted summary of commitments
            
        Returns:
            Call ID from Vapi
        """
        pass
    
    def format_summary(self, commitments: List[dict]) -> str:
        """
        Format commitments into natural language summary.
        
        Example output:
        "You have 3 pending commitments. First, send the AI proposal 
        to John by 8 PM tonight. Second, research competitor pricing 
        by Friday. Third, draft the quarterly report by next Monday."
        """
        pass
```

**Implementation Details**:
- Use Vapi REST API to trigger outbound calls
- Pass assistant ID and phone ID from environment variables
- Format summary in conversational style for voice delivery
- Include deadline urgency (tonight, tomorrow, this week)

### 6. Nightly Summary Job (`nightly_summary.py`)

**Purpose**: Scheduled job that queries pending commitments and triggers Vapi call.

**Interface**:
```python
async def run_nightly_summary():
    """
    Execute nightly summary workflow.
    
    Steps:
    1. Query pending commitments from Supabase
    2. Format summary text
    3. Trigger Vapi call
    4. Log results
    """
    pass

# For hackathon: manual trigger via endpoint
# For production: use APScheduler or cron
```

**Scheduling Options**:
- **Hackathon**: Manual trigger via `/trigger-summary` endpoint
- **Production**: APScheduler with cron expression `0 21 * * *` (9 PM daily)

### 7. Data Models (`models.py`)

**Purpose**: Pydantic models for request/response validation.

**Models**:
```python
from pydantic import BaseModel
from typing import List, Optional

class Commitment(BaseModel):
    task: str
    deadline: str
    related_person: str
    confidence: str  # "strong" or "weak"

class EmailDraft(BaseModel):
    recipient: str
    subject: str
    summary: str

class ExtractedData(BaseModel):
    commitments: List[Commitment]
    emails_to_draft: List[EmailDraft]
    research_tasks: List[str]
    notes: str

class OmiWebhookRequest(BaseModel):
    memory_id: str

class ProcessingResult(BaseModel):
    success: bool
    memory_id: str
    commitments_stored: int
    drafts_created: int
    errors: List[str]
```

## Data Models

### Supabase Tasks Table

| Column | Type | Description |
|--------|------|-------------|
| id | uuid | Primary key (auto-generated) |
| task | text | Commitment description |
| deadline | text | Deadline string (e.g., "tonight 8 PM", "Friday") |
| related_person | text | Person associated with commitment |
| confidence | text | "strong" or "weak" |
| status | text | "pending", "completed", "cancelled" |
| gmail_draft_id | text | Gmail draft ID if email commitment |
| created_at | timestamp | Record creation time |

### Omi Webhook Payload Structure

The webhook sends a memory_id that we use to fetch the full memory:

**Webhook Request**:
```json
{
  "memory_id": "mem_abc123xyz"
}
```

**Omi Memory Response** (via SDK):
```json
{
  "id": "mem_abc123xyz",
  "created_at": "2024-01-15T20:30:00Z",
  "transcript": "I'll send you the AI proposal by tonight 8 PM. Also need to research competitor pricing by Friday.",
  "structured_data": {...},
  "metadata": {...}
}
```

**Extracted Data** (from OpenAI):
```json
{
  "commitments": [
    {
      "task": "Send AI proposal",
      "deadline": "tonight 8 PM",
      "related_person": "John",
      "confidence": "strong"
    },
    {
      "task": "Research competitor pricing",
      "deadline": "Friday",
      "related_person": "",
      "confidence": "strong"
    }
  ],
  "emails_to_draft": [
    {
      "recipient": "john@example.com",
      "subject": "AI Proposal",
      "summary": "Sending the AI proposal we discussed"
    }
  ],
  "research_tasks": ["Research competitor pricing"],
  "notes": "Meeting went well, John is interested"
}
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*


### Property 1: Memory Retrieval
*For any* valid memory_id received via webhook, fetching the memory from Omi SDK should return a memory object containing at minimum an id and transcript field.

**Validates: Requirements 1.2**

### Property 2: Transcript Extraction
*For any* Omi memory object, extracting the transcript should return a non-empty string when the memory contains conversation data.

**Validates: Requirements 2.1**

### Property 3: Commitment Extraction Structure
*For any* transcript processed by the extractor, the returned ExtractedData must contain commitments list, emails_to_draft list, research_tasks list, and notes field, and each commitment must have task, deadline, related_person, and confidence fields where confidence is either "strong" or "weak".

**Validates: Requirements 2.2, 2.3, 2.4, 2.5, 2.6, 2.8**

### Property 4: Gmail Draft Field Completeness
*For any* email commitment with recipient, subject, and summary fields, creating a Gmail draft should result in a draft that contains all three fields populated correctly and returns a valid draft ID.

**Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5**

### Property 5: Commitment Storage Completeness
*For any* commitment, storing it in Supabase should create a record containing task, deadline, related_person, confidence, status (set to "pending"), and created_at timestamp, and if a gmail_draft_id is provided, it should be stored with the commitment.

**Validates: Requirements 4.1, 4.2, 4.3, 4.4**

### Property 6: Pending Commitments Query
*For any* set of commitments stored in the database, querying pending commitments should return only those with status="pending" and should include all required fields.

**Validates: Requirements 5.1**

### Property 7: Summary Formatting
*For any* list of commitments, formatting them into a summary should produce a natural language string that includes each task description and deadline.

**Validates: Requirements 5.2**

### Property 8: Vapi Call Trigger
*For any* formatted summary and phone number, triggering a Vapi call should invoke the Vapi API with the assistant ID, phone ID, phone number, and summary data.

**Validates: Requirements 5.3, 5.6**

### Property 9: API Key Security
*For any* log output or API response, the output should not contain any API keys or sensitive credentials (Omi key, OpenAI key, Gmail credentials, Supabase key, Vapi key).

**Validates: Requirements 6.4**

## Error Handling

### Webhook Processing Errors

**Invalid Memory ID**:
- Validate memory_id format before calling Omi SDK
- Return 400 Bad Request for invalid format
- Log validation errors

**Omi API Errors**:
- Catch Omi SDK exceptions when fetching memory
- Return 502 Bad Gateway if Omi API is unavailable
- Log Omi API errors with memory_id
- Retry once with exponential backoff

**Missing Transcript**:
- Check if memory contains transcript data
- Return 422 Unprocessable Entity if no transcript
- Log memories without transcripts

**OpenAI Extraction Errors**:
- Catch OpenAI API exceptions
- Retry once with exponential backoff
- If extraction fails, log error and return partial success
- Do not block webhook processing on extraction failure

### Gmail API Errors

**Authentication Failures**:
- Catch OAuth errors during token refresh
- Return clear error message with re-authentication instructions
- Log authentication errors
- Do not crash the application

**Draft Creation Failures**:
- Catch Gmail API exceptions
- Retry once with exponential backoff
- If retry fails, log error and continue processing other items
- Store commitment even if draft creation fails

**Rate Limiting**:
- Catch rate limit errors (429 status)
- Implement exponential backoff
- Queue failed drafts for retry

### Supabase Errors

**Connection Failures**:
- Catch connection timeout errors
- Retry database operations up to 3 times
- If all retries fail, return error to webhook caller
- Log connection errors with timestamps

**Constraint Violations**:
- Catch unique constraint or foreign key errors
- Return descriptive error message
- Do not retry on constraint violations

**Query Failures**:
- Catch query execution errors
- Log error with query details
- Return empty result set for queries
- Raise exception for insert/update operations

### Vapi API Errors

**Call Trigger Failures**:
- Catch Vapi API errors
- Log error with call parameters
- Do not retry automatically (voice calls are expensive)
- Return error status to caller

**Invalid Phone Number**:
- Validate phone number format before calling Vapi
- Return validation error if format is invalid
- Log validation failures

### Environment Configuration Errors

**Missing Environment Variables**:
- Check all required env vars at startup
- Fail fast with clear error message listing missing vars
- Do not start server if configuration is incomplete

**Invalid Credentials**:
- Validate credential format at startup
- Test connectivity to external services during health check
- Log credential validation errors

## Testing Strategy

### Unit Testing Approach

Unit tests focus on specific examples, edge cases, and error conditions for individual components. Use `pytest` as the testing framework with `pytest-asyncio` for async tests.

**Key Unit Test Areas**:
- Memory ID validation
- Omi SDK memory fetching with mock client
- Transcript extraction from memory objects
- OpenAI extraction with mock API responses
- Gmail draft creation with mock Gmail API client
- Supabase operations with mock database client
- Vapi call triggering with mock API client
- Environment variable loading and validation
- Error handling for each external service
- Summary formatting with various commitment structures

**Example Unit Tests**:
```python
# Test invalid memory ID
def test_invalid_memory_id():
    with pytest.raises(ValueError):
        validate_memory_id("invalid")

# Test empty transcript handling
def test_empty_transcript():
    result = extract_from_transcript("")
    assert result.commitments == []
    assert result.emails_to_draft == []

# Test Omi API error handling
def test_omi_api_failure():
    with pytest.raises(OmiAPIError):
        omi_client.get_memory("mem_nonexistent")
```

### Property-Based Testing Approach

Property-based tests verify universal properties across randomly generated inputs. Use `hypothesis` library for Python property-based testing. Each test should run minimum 100 iterations.

**Configuration**:
```python
from hypothesis import given, settings
import hypothesis.strategies as st

@settings(max_examples=100)
@given(...)
def test_property_...():
    pass
```

**Property Test Implementation**:
- Generate random memory IDs and test Omi client handling
- Generate random transcripts and test extraction
- Generate random commitments with various field values
- Generate random email drafts with different recipients/subjects
- Test that properties hold across all generated inputs
- Each property test references its design document property number

**Test Tagging Format**:
```python
# Feature: omi-exec-assistant, Property 3: Commitment Extraction Structure
@settings(max_examples=100)
@given(transcript=transcript_strategy())
def test_extraction_structure_property():
    ...
```

### Integration Testing

**Webhook End-to-End Flow**:
- Test complete flow from webhook receipt to database storage
- Use test database and mock external APIs
- Verify all components work together correctly

**OAuth Flow Testing**:
- Test Gmail OAuth callback handling
- Verify token storage and refresh

**Scheduled Job Testing**:
- Test nightly summary job execution
- Verify correct data retrieval and Vapi triggering

### Testing Libraries

- `pytest`: Test framework
- `pytest-asyncio`: Async test support
- `hypothesis`: Property-based testing
- `httpx`: HTTP client for testing FastAPI endpoints
- `pytest-mock`: Mocking external services
- `freezegun`: Time-based testing for scheduled jobs

### Test Organization

```
tests/
├── unit/
│   ├── test_omi_client.py
│   ├── test_extractor.py
│   ├── test_webhook_handler.py
│   ├── test_gmail_service.py
│   ├── test_supabase_service.py
│   ├── test_vapi_service.py
│   └── test_models.py
├── property/
│   ├── test_memory_retrieval_property.py
│   ├── test_extraction_property.py
│   ├── test_gmail_draft_property.py
│   ├── test_storage_property.py
│   └── test_summary_property.py
└── integration/
    ├── test_webhook_flow.py
    └── test_nightly_summary.py
```

## Implementation Notes

### Hackathon Optimization

**Phase 1 (30 min): Webhook → Omi SDK → Extract → Print JSON**
- Set up FastAPI skeleton
- Install and configure Omi Python SDK
- Create webhook endpoint that receives memory_id
- Fetch memory from Omi API
- Extract transcript
- Set up OpenAI client
- Extract commitments with OpenAI
- Print extracted JSON to console with rich formatting

**Phase 2 (45 min): Gmail Draft Working**
- Implement Gmail OAuth flow
- Create gmail_service.py
- Test draft creation manually
- Integrate with webhook handler
- For each extracted email, create draft
- Verify drafts appear in Gmail
- Print draft IDs to console

**Phase 3 (20 min): Supabase Insert**
- Implement supabase_service.py
- Create store_commitment method
- Test database insertion
- Integrate with webhook handler
- Store all commitments with draft IDs
- Verify records in Supabase dashboard
- Print record IDs to console

**Phase 4 (25 min): Night Summary + Vapi + Demo Polish**
- Implement nightly_summary.py
- Query pending commitments
- Format summary text
- Create vapi_service.py
- Add manual trigger endpoint
- Test Vapi call
- Add rich console formatting for demo
- Prepare demo script with sample transcript

### Demo Execution Tips

**Console Output Formatting**:
```python
from rich.console import Console
from rich.panel import Panel

console = Console()

# Pretty print webhook receipt
console.print(Panel("📥 Webhook Received", style="bold green"))
console.print(f"✅ Commitments: {len(payload.commitments)}")
console.print(f"📧 Emails to draft: {len(payload.emails_to_draft)}")

# Pretty print Gmail draft creation
console.print(Panel("📧 Gmail Draft Created", style="bold blue"))
console.print(f"Draft ID: {draft_id}")

# Pretty print Supabase storage
console.print(Panel("💾 Stored in Supabase", style="bold cyan"))
console.print(f"Record ID: {record_id}")
```

**Demo Flow Script**:
1. Start FastAPI server with `uvicorn main:app --reload`
2. Show Omi app on phone (you set up webhook)
3. Speak: "I'll send you the AI proposal by tonight 8 PM"
4. Omi processes and sends webhook with memory_id
5. Show webhook hitting backend (console output)
6. Show memory fetched from Omi SDK
7. Show transcript extracted
8. Show OpenAI extraction result (JSON)
9. Show Gmail draft created (open Gmail)
10. Show Supabase record (open Supabase dashboard)
11. Trigger manual summary: `curl -X POST http://localhost:8000/trigger-summary`
12. Show Vapi call initiated (check Vapi dashboard or receive actual call)

### Environment Variables

Required `.env` file:
```bash
# Omi API
OMI_API_KEY=omi_...

# OpenAI (for extraction)
OPENAI_API_KEY=sk-...

# Gmail API
GOOGLE_CLIENT_ID=...
GOOGLE_CLIENT_SECRET=...
GOOGLE_REFRESH_TOKEN=...

# Supabase
SUPABASE_URL=https://...supabase.co
SUPABASE_SERVICE_ROLE_KEY=...

# Vapi
VAPI_API_KEY=...
VAPI_ASSISTANT_ID=...
VAPI_PHONE_ID=...
USER_PHONE_NUMBER=+1234567890

# App Config
ENVIRONMENT=development
LOG_LEVEL=INFO
```

### Dependencies (`requirements.txt`)

```
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
python-dotenv==1.0.0
omi-python-sdk==1.0.0
openai==1.3.0
google-auth==2.23.4
google-auth-oauthlib==1.1.0
google-api-python-client==2.108.0
supabase==2.0.3
httpx==0.25.1
rich==13.7.0
apscheduler==3.10.4
pytest==7.4.3
pytest-asyncio==0.21.1
hypothesis==6.92.1
pytest-mock==3.12.0
freezegun==1.4.0
```

### Quick Start Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run server
uvicorn main:app --reload --port 8000

# Test webhook locally
curl -X POST http://localhost:8000/omi-webhook \
  -H "Content-Type: application/json" \
  -d @test_payload.json

# Trigger nightly summary manually
curl -X POST http://localhost:8000/trigger-summary

# Run tests
pytest tests/ -v

# Run property tests only
pytest tests/property/ -v
```
