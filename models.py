from pydantic import BaseModel, Field, validator
from typing import List, Optional


class Commitment(BaseModel):
    task: str
    deadline: str
    related_person: str
    confidence: str  # "strong" or "weak"
    
    @validator('confidence')
    def validate_confidence(cls, v):
        if v not in ['strong', 'weak']:
            raise ValueError('confidence must be either "strong" or "weak"')
        return v


class EmailDraft(BaseModel):
    recipient: str
    subject: str
    summary: str


class ExtractedData(BaseModel):
    commitments: List[Commitment] = Field(default_factory=list)
    emails_to_draft: List[EmailDraft] = Field(default_factory=list)
    research_tasks: List[str] = Field(default_factory=list)
    notes: str = ""


class OmiWebhookRequest(BaseModel):
    memory_id: Optional[str] = None
    session_id: Optional[str] = None
    segments: Optional[List[dict]] = None
    transcript: Optional[str] = None
    is_final: Optional[bool] = False


class ProcessingResult(BaseModel):
    success: bool
    memory_id: str
    commitments_stored: int
    drafts_created: int
    errors: List[str] = Field(default_factory=list)
    action_taken: Optional[str] = None
    call_id: Optional[str] = None
