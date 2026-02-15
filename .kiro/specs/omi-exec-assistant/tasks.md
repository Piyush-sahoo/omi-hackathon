# Implementation Plan: Omi Executive Assistant

## Overview

This implementation plan breaks down the Omi Executive Assistant into 4 phases aligned with the 2-hour hackathon timeline. Each phase builds incrementally toward a working demo that showcases real-time commitment extraction, Gmail draft creation, Supabase storage, and Vapi voice agent summaries.

## Tasks

- [x] 1. Phase 1: Project Setup and Webhook → Extract → Print JSON (30 min)
  - [x] 1.1 Initialize project structure and dependencies
    - Create project directory structure (main.py, omi_client.py, extractor.py, models.py, etc.)
    - Create requirements.txt with FastAPI, Omi SDK, OpenAI, and other dependencies
    - Create .env.example file with all required environment variables
    - Install dependencies with pip
    - _Requirements: 6.1, 6.2_
  
  - [x] 1.2 Create Pydantic data models
    - Implement Commitment, EmailDraft, ExtractedData models in models.py
    - Implement OmiWebhookRequest and ProcessingResult models
    - Add validation for confidence levels ("strong" or "weak")
    - _Requirements: 2.6, 2.8_
  
  - [x] 1.3 Implement Omi SDK client
    - Create OmiClient class in omi_client.py
    - Implement get_memory() method to fetch memory by ID
    - Implement get_transcript() method to extract transcript text
    - Add error handling for API failures
    - _Requirements: 1.1, 1.4_
  
  - [x] 1.4 Implement OpenAI commitment extractor
    - Create CommitmentExtractor class in extractor.py
    - Build extraction prompt with system message and JSON schema
    - Implement extract_from_transcript() using gpt-4o-mini with JSON mode
    - Parse OpenAI response into ExtractedData model
    - Handle empty transcripts and extraction failures
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8_
  
  - [x] 1.5 Create FastAPI webhook endpoint
    - Initialize FastAPI app in main.py with CORS middleware
    - Create POST /omi-webhook endpoint that accepts memory_id
    - Implement webhook handler that fetches memory, extracts transcript, and calls OpenAI
    - Add rich console formatting to print extracted JSON
    - Add health check endpoint GET /health
    - _Requirements: 1.1, 1.2, 7.1, 7.6_
  
  - [ ]* 1.6 Write property test for memory retrieval
    - **Property 1: Memory Retrieval**
    - **Validates: Requirements 1.2**
  
  - [ ]* 1.7 Write property test for transcript extraction
    - **Property 2: Transcript Extraction**
    - **Validates: Requirements 2.1**
  
  - [ ]* 1.8 Write property test for extraction structure
    - **Property 3: Commitment Extraction Structure**
    - **Validates: Requirements 2.2, 2.3, 2.4, 2.5, 2.6, 2.8**

- [x] 2. Phase 2: Gmail Draft Integration (45 min)
  - [x] 2.1 Set up Gmail OAuth flow
    - Create gmail_service.py with GmailService class
    - Implement OAuth authentication flow
    - Create GET /oauth2callback endpoint for OAuth redirect
    - Store refresh token in .env after first authentication
    - Add instructions for obtaining Gmail API credentials
    - _Requirements: 3.6, 3.7, 6.1_
  
  - [x] 2.2 Implement Gmail draft creation
    - Implement create_draft() method in GmailService
    - Format email body with professional template
    - Use Gmail API users.drafts.create endpoint
    - Return draft ID on success
    - Add error handling for authentication failures and rate limiting
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_
  
  - [x] 2.3 Integrate Gmail service with webhook handler
    - Import GmailService in webhook_handler.py
    - For each email in emails_to_draft, call create_draft()
    - Store draft IDs for later association with commitments
    - Add rich console output showing draft creation
    - Handle draft creation failures gracefully
    - _Requirements: 3.1, 7.3_
  
  - [ ]* 2.4 Write property test for Gmail draft completeness
    - **Property 4: Gmail Draft Field Completeness**
    - **Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5**
  
  - [ ]* 2.5 Write unit tests for Gmail error handling
    - Test authentication failure scenarios
    - Test rate limiting handling
    - Test invalid recipient email addresses
    - _Requirements: 3.6_

- [ ] 3. Checkpoint - Verify Gmail integration
  - Ensure webhook can create Gmail drafts, ask the user if questions arise.

- [x] 4. Phase 3: Supabase Storage (20 min)
  - [x] 4.1 Implement Supabase service
    - Create supabase_service.py with SupabaseService class
    - Implement store_commitment() method
    - Implement get_pending_commitments() method
    - Implement update_commitment_status() method
    - Add connection error handling with retry logic
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6_
  
  - [x] 4.2 Create Supabase database schema
    - Document SQL schema for tasks table in README
    - Include id, task, deadline, related_person, confidence, status, gmail_draft_id, created_at columns
    - Note: User's friend will create this table in Supabase dashboard
    - _Requirements: 4.1, 4.2, 4.3, 4.4_
  
  - [x] 4.3 Integrate Supabase with webhook handler
    - Import SupabaseService in webhook_handler.py
    - For each commitment, call store_commitment() with draft ID if available
    - Add rich console output showing database insertion
    - Return ProcessingResult with counts of stored commitments and created drafts
    - _Requirements: 4.1, 4.2, 4.3, 7.4_
  
  - [ ]* 4.4 Write property test for commitment storage
    - **Property 5: Commitment Storage Completeness**
    - **Validates: Requirements 4.1, 4.2, 4.3, 4.4**
  
  - [ ]* 4.5 Write property test for pending commitments query
    - **Property 6: Pending Commitments Query**
    - **Validates: Requirements 5.1**

- [x] 5. Phase 4: Vapi Voice Agent and Demo Polish (25 min)
  - [x] 5.1 Implement Vapi service
    - Create vapi_service.py with VapiService class
    - Implement trigger_call() method using Vapi REST API
    - Implement format_summary() to convert commitments to natural language
    - Add error handling for call trigger failures
    - _Requirements: 5.3, 5.5, 5.6_
  
  - [x] 5.2 Implement nightly summary job
    - Create nightly_summary.py with run_nightly_summary() function
    - Query pending commitments from Supabase
    - Format summary text with deadline urgency
    - Trigger Vapi call with summary
    - Skip call if no pending commitments
    - _Requirements: 5.1, 5.2, 5.4_
  
  - [x] 5.3 Add manual summary trigger endpoint
    - Create POST /trigger-summary endpoint in main.py
    - Call run_nightly_summary() function
    - Return summary result with call ID
    - Add rich console output for demo
    - _Requirements: 5.1, 5.2, 5.3, 7.5_
  
  - [x] 5.4 Polish demo output and logging
    - Add rich panels and formatting for all console output
    - Create clear visual separation between webhook steps
    - Add emoji indicators for different actions (📥 webhook, 📧 draft, 💾 storage, 📞 call)
    - Ensure all JSON output is pretty-printed
    - Add demo script documentation in README
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 7.6_
  
  - [ ]* 5.5 Write property test for summary formatting
    - **Property 7: Summary Formatting**
    - **Validates: Requirements 5.2**
  
  - [ ]* 5.6 Write property test for Vapi call trigger
    - **Property 8: Vapi Call Trigger**
    - **Validates: Requirements 5.3, 5.6**
  
  - [ ]* 5.7 Write property test for API key security
    - **Property 9: API Key Security**
    - **Validates: Requirements 6.4**

- [ ] 6. Final Checkpoint - End-to-End Demo Verification
  - Ensure all tests pass, verify complete demo flow works, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional property-based tests and can be skipped for faster MVP delivery
- Each phase builds on the previous one - complete phases sequentially
- Phase 1 establishes the core extraction pipeline
- Phase 2 adds Gmail automation
- Phase 3 adds persistent storage
- Phase 4 adds voice agent and demo polish
- Checkpoints ensure incremental validation at key milestones
- All property tests should run minimum 100 iterations using hypothesis library
- Unit tests focus on error handling and edge cases
- The demo script in Phase 4 should showcase the complete flow from transcript to voice call
