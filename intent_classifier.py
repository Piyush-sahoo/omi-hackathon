"""
Intent classification for action-based commands.
"""
import json
from openai import OpenAI
from typing import Dict, Optional


INTENT_SYSTEM_PROMPT = """You are an intent classifier for a business operations AI assistant.

Analyze the transcript and determine if the user wants to trigger an immediate action.

Return STRICT JSON:
{
  "intent": "CALL_SOMEONE" | "SCHEDULE_CALL" | "COMMITMENT" | "NONE",
  "target_person": "name of person to call (if CALL_SOMEONE)",
  "target_phone": "phone number if mentioned",
  "message": "message to deliver (if CALL_SOMEONE)",
  "time": "when to call (if SCHEDULE_CALL)",
  "confidence": "high" | "medium" | "low"
}

Intent Types:
- CALL_SOMEONE: User wants to call someone NOW with a message
  Example: "Call John and tell him I'm running late"
  Example: "Phone Sarah and say I'll be there in 10 minutes"

- SCHEDULE_CALL: User wants to be called at a specific time
  Example: "Call me at 5 PM with today's summary"
  Example: "Remind me at 3 PM about the meeting"

- COMMITMENT: Regular commitment tracking (existing feature)
  Example: "I'll send the proposal by Friday"
  Example: "Need to email John about the report"

- NONE: Just conversation, no action needed

Rules:
- Only return CALL_SOMEONE if user explicitly wants to call someone else
- Extract phone number if mentioned (format: +919148227303)
- Extract the exact message to deliver
- Be conservative - if unsure, return COMMITMENT or NONE
"""


class IntentClassifier:
    """Classify user intent for action routing."""
    
    def __init__(self, openai_api_key: str):
        """Initialize OpenAI client."""
        self.client = OpenAI(api_key=openai_api_key)
    
    def classify(self, transcript: str) -> Dict:
        """
        Classify intent from transcript.
        
        Args:
            transcript: Raw transcript text
            
        Returns:
            Dictionary with intent, target, message, etc.
        """
        if not transcript or transcript.strip() == "":
            return {
                "intent": "NONE",
                "confidence": "high"
            }
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": INTENT_SYSTEM_PROMPT},
                    {"role": "user", "content": f"Transcript:\n{transcript}"}
                ],
                response_format={"type": "json_object"},
                temperature=0.3
            )
            
            content = response.choices[0].message.content
            intent_data = json.loads(content)
            
            return intent_data
        
        except Exception as e:
            print(f"⚠️  Intent classification error: {str(e)}")
            return {
                "intent": "COMMITMENT",
                "confidence": "low"
            }
