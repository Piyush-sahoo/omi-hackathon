# AI Agent Setup Guide

## Overview
The system now uses OpenAI function calling to create a fully agentic assistant that can:
- Make phone calls (to you or Kush)
- Store conversations in Supabase
- Create Gmail drafts
- Manage tasks and commitments
- Retrieve day summaries from Omi

## Webhook Configuration in Omi

Configure these webhooks in your Omi developer settings:

### 1. Real-time Transcript
**Event**: Real-time Transcript (Transcript received)
**URL**: `https://3860-2401-4900-1cba-639b-31cd-b5a6-7f67-31b4.ngrok-free.app/omi-webhook`
**Purpose**: Processes live transcripts with 30-chunk context buffer

### 2. Conversation Events
**Event**: Conversation Events (New conversation created)
**URL**: `https://3860-2401-4900-1cba-639b-31cd-b5a6-7f67-31b4.ngrok-free.app/conversation-events`
**Purpose**: Stores completed conversations in Supabase

### 3. Day Summary
**Event**: Day Summary (Summary generated)
**URL**: `https://3860-2401-4900-1cba-639b-31cd-b5a6-7f67-31b4.ngrok-free.app/day-summary`
**Purpose**: Retrieves day summary and calls you with the summary

## Contact Directory

The agent knows these contacts:

- **User** (you): +919148227303
- **Kush** (friend): +916002935745

## How It Works

### New Flow (Fixed!)

**Real-time Transcript Webhook** (`/omi-webhook`):
- Receives transcript chunks as you speak
- Buffers them (keeps last 30 chunks)
- Does NOT process or take actions
- Just acknowledges receipt

**Conversation Events Webhook** (`/conversation-events`):
- Triggered when conversation completes
- Fetches FULL transcript from Omi
- Step 1: Stores conversation in Supabase
- Step 2: Processes with AI Agent (GPT-4)
- Step 3: Takes actions (calls, emails, tasks)

This ensures:
1. ✅ Full context is available before processing
2. ✅ No premature actions on incomplete sentences
3. ✅ Better reasoning with GPT-4
4. ✅ Proper flow: Store → Process → Act

### AI Agent with Function Calling
The agent has access to these tools:

1. **trigger_vapi_call** - Make phone calls
   - "Call me" → Calls +919148227303
   - "Call Kush" → Calls +916002935745

2. **store_conversation** - Save transcripts to Supabase

3. **create_gmail_draft** - Create email drafts

4. **store_commitment** - Save tasks/commitments

5. **get_day_summary** - Retrieve Omi memories

6. **get_pending_tasks** - Query tasks from database

### Example Flows

#### Flow 1: "Call me and tell me what I need to do today"
1. Transcript chunks buffered: "Call me and tell me" + "what I need to do today"
2. Combined: "Call me and tell me what I need to do today"
3. Agent calls `get_pending_tasks()` to fetch tasks
4. Agent calls `trigger_vapi_call(person_name="User", phone_number="+919148227303", message="Here are your tasks: ...")`
5. Vapi calls you with the task list

#### Flow 2: "Call Kush and tell him I'm running late"
1. Transcript buffered and combined
2. Agent calls `trigger_vapi_call(person_name="Kush", phone_number="+916002935745", message="I'm running late")`
3. Vapi calls Kush

#### Flow 3: Day Summary Webhook
1. Omi triggers day summary webhook
2. Agent calls `get_day_summary()` to fetch Omi memories
3. Agent calls `trigger_vapi_call()` to call you with summary
4. You receive call with your day's activities

## Database Setup

Run the updated SQL schema in Supabase:

```sql
-- Already exists: tasks table

-- New: conversations table
create table if not exists conversations (
  id uuid default gen_random_uuid() primary key,
  transcript text not null,
  summary text,
  created_at timestamp default now()
);
```

## Testing

### Test 1: Call Yourself
Say to Omi: "Hey Omi, give me a call and tell me what I need to do today"

Expected:
- Transcript chunks buffered
- Agent fetches pending tasks
- Vapi calls +919148227303

### Test 2: Call Kush
Say to Omi: "Call my friend Kush and tell him I'll be there in 10 minutes"

Expected:
- Agent extracts: person=Kush, phone=+916002935745, message="I'll be there in 10 minutes"
- Vapi calls Kush

### Test 3: Store Conversation
Complete a conversation on Omi. When it ends:

Expected:
- Conversation Events webhook triggered
- Full transcript stored in Supabase conversations table

### Test 4: Day Summary
Wait for Omi to generate day summary (or trigger manually):

Expected:
- Day Summary webhook triggered
- Agent fetches memories from Omi
- Agent calls you with summary

## Advantages of This Approach

1. **Context Awareness**: 30-chunk buffer solves sentence splitting
2. **Agentic**: OpenAI decides which tools to call
3. **Flexible**: Easy to add new tools/functions
4. **Reliable**: Function calling is more reliable than intent classification
5. **Scalable**: Can add more contacts, tools, integrations

## Next Steps

1. Run updated server: `python main.py`
2. Configure webhooks in Omi dashboard
3. Run SQL to create conversations table
4. Test each flow
5. Add more contacts to CONTACTS dict in agent_tools.py if needed
