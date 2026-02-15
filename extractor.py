import json
from openai import OpenAI
from models import ExtractedData, Commitment, EmailDraft


SYSTEM_PROMPT = """You are an executive assistant AI. From the transcript, extract:
- Commitments made (with deadlines)
- Emails promised (recipient, subject, summary)
- Research tasks (as simple strings)
- Related persons

Return STRICT JSON in this exact format:
{
  "commitments": [
    {
      "task": "string describing the task",
      "deadline": "string with deadline or 'not specified'",
      "related_person": "name or empty string",
      "confidence": "strong"
    }
  ],
  "emails_to_draft": [
    {
      "recipient": "email@example.com",
      "subject": "email subject",
      "summary": "brief summary of what to write"
    }
  ],
  "research_tasks": ["task 1", "task 2"],
  "notes": "any additional context"
}

IMPORTANT RULES:
- confidence must be EXACTLY either "strong" or "weak" (lowercase)
- Use "strong" for definite commitments ("I will", "I'll", "I need to")
- Use "weak" for tentative commitments ("I might", "I'll try", "maybe")
- research_tasks must be an array of STRINGS, not objects
- Extract email addresses when mentioned
- If no deadline mentioned, use "not specified"
- If no related person, use empty string ""
- Return valid JSON only, no markdown or extra text
"""


class CommitmentExtractor:
    """Extract commitments, emails, and tasks from transcripts using OpenAI."""
    
    def __init__(self, openai_api_key: str):
        """Initialize OpenAI client."""
        self.client = OpenAI(api_key=openai_api_key)
    
    def extract_from_transcript(self, transcript: str) -> ExtractedData:
        """
        Extract structured data from transcript using OpenAI.
        
        Args:
            transcript: Raw transcript text from Omi
            
        Returns:
            ExtractedData with commitments, emails, tasks
        """
        if not transcript or transcript.strip() == "":
            return ExtractedData()
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"Transcript:\n{transcript}"}
                ],
                response_format={"type": "json_object"},
                temperature=0.3
            )
            
            content = response.choices[0].message.content
            data = json.loads(content)
            
            # Parse into Pydantic models
            commitments = [Commitment(**c) for c in data.get("commitments", [])]
            emails = [EmailDraft(**e) for e in data.get("emails_to_draft", [])]
            research_tasks = data.get("research_tasks", [])
            notes = data.get("notes", "")
            
            return ExtractedData(
                commitments=commitments,
                emails_to_draft=emails,
                research_tasks=research_tasks,
                notes=notes
            )
        
        except Exception as e:
            print(f"⚠️  Extraction error: {str(e)}")
            return ExtractedData()
