"""
Webhook handler that orchestrates the full pipeline:
1. Fetch memory from Omi
2. Classify intent (CALL_SOMEONE, COMMITMENT, etc.)
3. Route to appropriate handler
4. Extract commitments with OpenAI
5. Create Gmail drafts
6. Store in Supabase
"""
from typing import List, Optional
from models import ProcessingResult, ExtractedData
from omi_client import OmiClient
from extractor import CommitmentExtractor
from intent_classifier import IntentClassifier
from gmail_service import GmailService
from call_action_handler import CallActionHandler
from rich.console import Console
from rich.panel import Panel

console = Console()


class WebhookHandler:
    """Orchestrates processing of Omi webhooks with intent-based routing."""
    
    def __init__(
        self,
        omi_client: OmiClient,
        extractor: CommitmentExtractor,
        intent_classifier: IntentClassifier,
        gmail_service: Optional[GmailService] = None,
        supabase_service = None,
        call_handler: Optional[CallActionHandler] = None
    ):
        self.omi_client = omi_client
        self.extractor = extractor
        self.intent_classifier = intent_classifier
        self.gmail_service = gmail_service
        self.supabase_service = supabase_service
        self.call_handler = call_handler
    
    async def process_webhook(self, memory_id: str) -> ProcessingResult:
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
        errors = []
        drafts_created = 0
        commitments_stored = 0
        
        try:
            # Step 1: Fetch memory
            console.print("\n🔍 Fetching memory from Omi API...")
            memory = self.omi_client.get_memory(memory_id)
            console.print("✅ Memory fetched")
            
            # Step 2: Extract transcript
            console.print("\n📝 Extracting transcript...")
            transcript = self.omi_client.get_transcript(memory_id)
            console.print(f"Transcript: {transcript[:100]}...")
            
            # Step 2.5: Classify intent
            console.print("\n🎯 Classifying intent...")
            intent_data = self.intent_classifier.classify(transcript)
            intent = intent_data.get("intent", "COMMITMENT")
            confidence = intent_data.get("confidence", "low")
            
            console.print(Panel(
                f"Intent: {intent}\nConfidence: {confidence}",
                style="yellow"
            ))
            
            # Step 2.6: Handle SCHEDULE_CALL intent (user wants to BE called)
            if intent == "SCHEDULE_CALL" and self.call_handler:
                user_phone = "+919148227303"  # From user's profile
                message = intent_data.get("message", "Here's your daily summary")
                
                console.print(Panel(
                    f"� SCHEDULE CALL DETECTED!\n"
                    f"Calling user at: {user_phone}\n"
                    f"Purpose: {message}",
                    style="bold magenta"
                ))
                
                call_result = self.call_handler.trigger_immediate_call(
                    target_phone=user_phone,
                    message=message,
                    target_person="User"
                )
                
                if call_result.get("success"):
                    return ProcessingResult(
                        success=True,
                        memory_id=memory_id,
                        commitments_stored=0,
                        drafts_created=0,
                        errors=[],
                        action_taken=f"Calling you now",
                        call_id=call_result.get("call_id")
                    )
            
            # Step 2.7: Handle CALL_SOMEONE intent (user wants to call someone else)
            if intent == "CALL_SOMEONE" and self.call_handler:
                target_phone = intent_data.get("target_phone")
                target_person = intent_data.get("target_person", "someone")
                message = intent_data.get("message", "")
                
                if target_phone and message:
                    console.print(Panel(
                        f"🚨 IMMEDIATE CALL ACTION DETECTED!\n"
                        f"Target: {target_person} ({target_phone})\n"
                        f"Message: {message}",
                        style="bold magenta"
                    ))
                    
                    # Trigger immediate call
                    call_result = self.call_handler.trigger_immediate_call(
                        target_phone=target_phone,
                        message=message,
                        target_person=target_person
                    )
                    
                    if call_result.get("success"):
                        return ProcessingResult(
                            success=True,
                            memory_id=memory_id,
                            commitments_stored=0,
                            drafts_created=0,
                            errors=[],
                            action_taken=f"Called {target_person}",
                            call_id=call_result.get("call_id")
                        )
                else:
                    console.print("⚠️  Missing phone number or message", style="yellow")
            
            # Step 3: Extract commitments (for COMMITMENT or other intents)
            console.print("\n🤖 Extracting commitments with OpenAI...")
            extracted_data = self.extractor.extract_from_transcript(transcript)
            
            console.print(f"✅ Found {len(extracted_data.commitments)} commitments")
            console.print(f"✅ Found {len(extracted_data.emails_to_draft)} emails")
            
            # Step 4: Create Gmail drafts
            if self.gmail_service and extracted_data.emails_to_draft:
                console.print("\n📧 Creating Gmail drafts...")
                for email in extracted_data.emails_to_draft:
                    try:
                        draft_id = self.gmail_service.create_draft_with_template(
                            recipient=email.recipient,
                            subject=email.subject,
                            summary=email.summary
                        )
                        console.print(f"  ✅ Draft created: {draft_id}")
                        drafts_created += 1
                        
                        # Store draft_id with commitment if applicable
                        # (will be used in Supabase storage)
                        
                    except Exception as e:
                        error_msg = f"Failed to create draft for {email.recipient}: {str(e)}"
                        console.print(f"  ⚠️  {error_msg}", style="yellow")
                        errors.append(error_msg)
            
            # Step 5: Store in Supabase (Phase 3)
            if self.supabase_service:
                console.print("\n💾 Storing commitments in Supabase...")
                
                # Store all commitments
                for commitment in extracted_data.commitments:
                    try:
                        # Find matching draft_id if this commitment has an associated email
                        draft_id = None
                        # (In a real implementation, we'd match commitments to drafts more intelligently)
                        
                        record_id = self.supabase_service.store_commitment(
                            task=commitment.task,
                            deadline=commitment.deadline,
                            related_person=commitment.related_person,
                            confidence=commitment.confidence,
                            gmail_draft_id=draft_id
                        )
                        console.print(f"  ✅ Stored: {record_id}")
                        commitments_stored += 1
                        
                    except Exception as e:
                        error_msg = f"Failed to store commitment: {str(e)}"
                        console.print(f"  ⚠️  {error_msg}", style="yellow")
                        errors.append(error_msg)
            
            return ProcessingResult(
                success=True,
                memory_id=memory_id,
                commitments_stored=commitments_stored,
                drafts_created=drafts_created,
                errors=errors
            )
        
        except Exception as e:
            error_msg = f"Webhook processing failed: {str(e)}"
            console.print(f"\n❌ {error_msg}", style="bold red")
            errors.append(error_msg)
            
            return ProcessingResult(
                success=False,
                memory_id=memory_id,
                commitments_stored=commitments_stored,
                drafts_created=drafts_created,
                errors=errors
            )

    
    async def process_transcript_direct(self, transcript: str) -> ProcessingResult:
        """
        Process transcript directly (for real-time mode).
        
        Args:
            transcript: Complete transcript text
            
        Returns:
            ProcessingResult with status and created resources
        """
        errors = []
        drafts_created = 0
        commitments_stored = 0
        
        try:
            console.print("\n🎯 Classifying intent...")
            intent_data = self.intent_classifier.classify(transcript)
            intent = intent_data.get("intent", "COMMITMENT")
            confidence = intent_data.get("confidence", "low")
            
            console.print(Panel(
                f"Intent: {intent}\nConfidence: {confidence}",
                style="yellow"
            ))
            
            # Handle SCHEDULE_CALL intent (user wants to BE called)
            if intent == "SCHEDULE_CALL" and self.call_handler:
                # User wants to be called - use default user phone number
                user_phone = "+919148227303"  # From user's profile
                message = intent_data.get("message", "Here's your daily summary")
                
                console.print(Panel(
                    f"� SCHEDULE CALL DETECTED!\n"
                    f"Calling user at: {user_phone}\n"
                    f"Purpose: {message}",
                    style="bold magenta"
                ))
                
                # Trigger call to user
                call_result = self.call_handler.trigger_immediate_call(
                    target_phone=user_phone,
                    message=message,
                    target_person="User"
                )
                
                if call_result.get("success"):
                    return ProcessingResult(
                        success=True,
                        memory_id="realtime",
                        commitments_stored=0,
                        drafts_created=0,
                        errors=[],
                        action_taken=f"Calling you now",
                        call_id=call_result.get("call_id")
                    )
            
            # Handle CALL_SOMEONE intent (user wants to call someone else)
            if intent == "CALL_SOMEONE" and self.call_handler:
                target_phone = intent_data.get("target_phone")
                target_person = intent_data.get("target_person", "someone")
                message = intent_data.get("message", "")
                
                if target_phone and message:
                    console.print(Panel(
                        f"🚨 IMMEDIATE CALL ACTION DETECTED!\n"
                        f"Target: {target_person} ({target_phone})\n"
                        f"Message: {message}",
                        style="bold magenta"
                    ))
                    
                    call_result = self.call_handler.trigger_immediate_call(
                        target_phone=target_phone,
                        message=message,
                        target_person=target_person
                    )
                    
                    if call_result.get("success"):
                        return ProcessingResult(
                            success=True,
                            memory_id="realtime",
                            commitments_stored=0,
                            drafts_created=0,
                            errors=[],
                            action_taken=f"Called {target_person}",
                            call_id=call_result.get("call_id")
                        )
            
            # Extract commitments
            console.print("\n🤖 Extracting commitments with OpenAI...")
            extracted_data = self.extractor.extract_from_transcript(transcript)
            
            console.print(f"✅ Found {len(extracted_data.commitments)} commitments")
            console.print(f"✅ Found {len(extracted_data.emails_to_draft)} emails")
            
            # Create Gmail drafts
            if self.gmail_service and extracted_data.emails_to_draft:
                console.print("\n📧 Creating Gmail drafts...")
                for email in extracted_data.emails_to_draft:
                    try:
                        draft_id = self.gmail_service.create_draft_with_template(
                            recipient=email.recipient,
                            subject=email.subject,
                            summary=email.summary
                        )
                        console.print(f"  ✅ Draft created: {draft_id}")
                        drafts_created += 1
                    except Exception as e:
                        error_msg = f"Failed to create draft: {str(e)}"
                        console.print(f"  ⚠️  {error_msg}", style="yellow")
                        errors.append(error_msg)
            
            # Store in Supabase
            if self.supabase_service:
                console.print("\n💾 Storing commitments in Supabase...")
                for commitment in extracted_data.commitments:
                    try:
                        record_id = self.supabase_service.store_commitment(
                            task=commitment.task,
                            deadline=commitment.deadline,
                            related_person=commitment.related_person,
                            confidence=commitment.confidence,
                            gmail_draft_id=None
                        )
                        console.print(f"  ✅ Stored: {record_id}")
                        commitments_stored += 1
                    except Exception as e:
                        error_msg = f"Failed to store commitment: {str(e)}"
                        console.print(f"  ⚠️  {error_msg}", style="yellow")
                        errors.append(error_msg)
            
            return ProcessingResult(
                success=True,
                memory_id="realtime",
                commitments_stored=commitments_stored,
                drafts_created=drafts_created,
                errors=errors
            )
        
        except Exception as e:
            error_msg = f"Processing failed: {str(e)}"
            console.print(f"\n❌ {error_msg}", style="bold red")
            errors.append(error_msg)
            
            return ProcessingResult(
                success=False,
                memory_id="realtime",
                commitments_stored=commitments_stored,
                drafts_created=drafts_created,
                errors=errors
            )
