# Requirements Document

## Introduction

The Omi Autonomous Executive Assistant is a hackathon project designed to automatically capture commitments from real-time conversation transcripts, extract actionable items using LLM, create Gmail drafts for promised emails, store commitments in a knowledge base, and deliver nightly AI voice call summaries. The system is optimized for rapid development within a 2-hour time constraint.

## Glossary

- **Omi_App**: The source application providing real-time conversation transcripts
- **Transcript_Listener**: Component that receives and processes real-time transcripts from Omi
- **Extractor**: LLM-powered component that identifies commitments, emails, deadlines, and tasks from transcripts
- **Gmail_Service**: Component that creates draft emails in Gmail
- **Knowledge_Base**: Supabase-backed storage for commitments and tasks
- **Nightly_Summary**: Component that generates end-of-day summaries
- **Voice_Agent_Service**: Vapi-based component that triggers AI voice agent calls to deliver summaries
- **Commitment**: A promise or obligation extracted from conversation (email to send, task to complete, deadline to meet)
- **Confidence_Level**: Classification of extraction certainty (strong or weak)

## Requirements

### Requirement 1: Real-Time Transcript Processing

**User Story:** As a user, I want the system to listen to my Omi app transcripts in real-time, so that commitments are captured as I make them during conversations.

#### Acceptance Criteria

1. WHEN the Omi_App produces a transcript, THE Transcript_Listener SHALL receive it within 5 seconds
2. WHEN a transcript is received, THE Transcript_Listener SHALL forward it to the Extractor for processing
3. WHEN the Transcript_Listener encounters a connection error, THE system SHALL log the error and attempt reconnection
4. THE Transcript_Listener SHALL use the Omi Python SDK for all transcript retrieval operations

### Requirement 2: Commitment and Task Extraction

**User Story:** As a user, I want the system to automatically identify commitments, emails, deadlines, and tasks from my conversations, so that I don't have to manually track what I've promised.

#### Acceptance Criteria

1. WHEN a transcript is processed, THE Extractor SHALL use OpenAI gpt-4o-mini to analyze the content
2. WHEN analyzing transcripts, THE Extractor SHALL identify commitments with associated deadlines
3. WHEN analyzing transcripts, THE Extractor SHALL identify emails to draft including recipient, subject, and summary
4. WHEN analyzing transcripts, THE Extractor SHALL identify research tasks
5. WHEN analyzing transcripts, THE Extractor SHALL identify related persons for each commitment
6. WHEN analyzing transcripts, THE Extractor SHALL assign a confidence level (strong or weak) to each extraction
7. WHEN no commitments are found, THE Extractor SHALL return an empty result set
8. THE Extractor SHALL output structured JSON containing all extracted information

### Requirement 3: Automated Gmail Draft Creation

**User Story:** As a user, I want the system to automatically create Gmail drafts for emails I've promised to send, so that I can quickly review and send them without starting from scratch.

#### Acceptance Criteria

1. WHEN the Extractor identifies an email commitment, THE Gmail_Service SHALL create a draft in the user's Gmail account
2. WHEN creating a draft, THE Gmail_Service SHALL populate the recipient field with the extracted recipient
3. WHEN creating a draft, THE Gmail_Service SHALL populate the subject line with the extracted subject
4. WHEN creating a draft, THE Gmail_Service SHALL populate the body with the extracted summary
5. WHEN a draft is created, THE Gmail_Service SHALL return the draft ID
6. WHEN Gmail API authentication fails, THE Gmail_Service SHALL return an error with authentication instructions
7. THE Gmail_Service SHALL use the Gmail API for all draft operations

### Requirement 4: Knowledge Base Storage

**User Story:** As a user, I want all my commitments stored in a persistent database, so that I can track and review them over time.

#### Acceptance Criteria

1. WHEN a commitment is extracted, THE Knowledge_Base SHALL store it in Supabase
2. WHEN storing a commitment, THE Knowledge_Base SHALL record the task description, deadline, related person, confidence level, and creation timestamp
3. WHEN a Gmail draft is created, THE Knowledge_Base SHALL store the draft ID with the associated commitment
4. WHEN storing a commitment, THE Knowledge_Base SHALL set the initial status to "pending"
5. WHEN a database connection error occurs, THE Knowledge_Base SHALL return an error and not lose the commitment data
6. THE Knowledge_Base SHALL use Supabase Postgres for all storage operations

### Requirement 5: Nightly Voice Agent Summary

**User Story:** As a user, I want to receive an AI voice agent call at night summarizing my commitments, so that I'm reminded of what I need to do.

#### Acceptance Criteria

1. WHEN the scheduled time arrives (9 PM), THE Nightly_Summary SHALL query all pending commitments from the Knowledge_Base
2. WHEN commitments are retrieved, THE Nightly_Summary SHALL format them into a structured summary
3. WHEN the summary is ready, THE Voice_Agent_Service SHALL trigger a Vapi voice agent call with the summary data
4. WHEN no pending commitments exist, THE system SHALL not initiate a call
5. THE Voice_Agent_Service SHALL use Vapi API for all voice agent operations
6. THE Voice_Agent_Service SHALL pass the user's phone number and summary data to Vapi

### Requirement 6: System Configuration and Environment

**User Story:** As a developer, I want all API keys and configuration stored securely in environment variables, so that credentials are not exposed in code.

#### Acceptance Criteria

1. THE system SHALL load all API keys from a .env file
2. THE system SHALL require OpenAI API key, Gmail API credentials, Supabase URL and key, and Vapi API key
3. WHEN a required environment variable is missing, THE system SHALL fail startup with a clear error message
4. THE system SHALL not log or expose API keys in any output

### Requirement 7: Demo Flow Execution

**User Story:** As a hackathon presenter, I want a smooth 2-minute demo flow, so that I can showcase all features effectively.

#### Acceptance Criteria

1. WHEN a demo transcript is processed (e.g., "I'll send you the AI proposal by tonight 8 PM"), THE system SHALL display the transcript in real-time
2. WHEN extraction completes, THE system SHALL display the extracted task on a dashboard or console
3. WHEN a Gmail draft is created, THE system SHALL display confirmation with the draft ID
4. WHEN a Supabase row is inserted, THE system SHALL display confirmation with the record ID
5. WHEN demonstrating the voice agent, THE system SHALL trigger a Vapi call or play a sample recording
6. THE system SHALL format all console output with clear labels and visual separation

### Requirement 8: Hackathon Time Constraints

**User Story:** As a hackathon participant, I want the implementation broken into phases, so that I can deliver a working demo within 2 hours.

#### Acceptance Criteria

1. THE implementation SHALL follow a phased approach: Phase 1 (transcript to JSON), Phase 2 (Gmail integration), Phase 3 (Supabase storage), Phase 4 (Vapi voice agent and demo polish)
2. WHEN Phase 1 completes, THE system SHALL successfully print extracted JSON from transcripts
3. WHEN Phase 2 completes, THE system SHALL successfully create Gmail drafts
4. WHEN Phase 3 completes, THE system SHALL successfully insert records into Supabase
5. WHEN Phase 4 completes, THE system SHALL have a polished demo with Vapi voice agent capability
