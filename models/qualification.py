"""
Qualification result model for AI-powered lead scoring and analysis.
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, Dict
from datetime import datetime
from .prospect import LinkedInProspect


class QualificationResult(BaseModel):
    """AI-powered qualification result with comprehensive scoring."""
    
    prospect: LinkedInProspect = Field(..., description="The prospect being qualified")
    overall_score: float = Field(..., ge=0.0, le=10.0, description="Overall qualification score (0-10)")
    budget_score: float = Field(..., ge=0.0, le=10.0, description="Budget capability score (0-10)")
    authority_score: float = Field(..., ge=0.0, le=10.0, description="Decision-making authority score (0-10)")
    need_score: float = Field(..., ge=0.0, le=10.0, description="Need/pain point score (0-10)")
    timeline_score: float = Field(..., ge=0.0, le=10.0, description="Timeline urgency score (0-10)")
    reasoning: str = Field(..., min_length=50, description="Detailed reasoning for scores")
    recommended_approach: str = Field(..., min_length=20, description="Recommended outreach approach")
    next_contact_date: Optional[datetime] = Field(None, description="Recommended next contact date")
    contact_info: Dict[str, str] = Field(default_factory=dict, description="Additional contact information")
    qualification_date: datetime = Field(default_factory=datetime.now, description="Qualification timestamp")
    ai_model_used: str = Field(default="gpt-4", description="AI model used for qualification")
    confidence_level: float = Field(default=0.8, ge=0.0, le=1.0, description="AI confidence in qualification")
    
    @validator('overall_score', 'budget_score', 'authority_score', 'need_score', 'timeline_score')
    def validate_scores(cls, v):
        """Validate score ranges."""
        if not 0.0 <= v <= 10.0:
            raise ValueError(f'Score must be between 0.0 and 10.0, got {v}')
        return round(v, 2)
    
    @validator('reasoning')
    def validate_reasoning(cls, v):
        """Validate reasoning length and content."""
        if len(v.strip()) < 50:
            raise ValueError('Reasoning must be at least 50 characters long')
        return v.strip()
    
    @validator('recommended_approach')
    def validate_approach(cls, v):
        """Validate recommended approach."""
        valid_approaches = [
            'direct_linkedin_message',
            'email_outreach',
            'phone_call',
            'linkedin_connection_request',
            'referral_introduction',
            'content_engagement',
            'event_networking'
        ]
        if v not in valid_approaches:
            raise ValueError(f'Invalid approach: {v}. Must be one of {valid_approaches}')
        return v
    
    def is_high_priority(self) -> bool:
        """Check if this is a high-priority lead."""
        return self.overall_score >= 8.0 and self.authority_score >= 7.0
    
    def is_qualified(self, threshold: float = 7.0) -> bool:
        """Check if lead meets qualification threshold."""
        return self.overall_score >= threshold
    
    def get_priority_level(self) -> str:
        """Get priority level based on scores."""
        if self.overall_score >= 8.5:
            return "critical"
        elif self.overall_score >= 7.5:
            return "high"
        elif self.overall_score >= 6.5:
            return "medium"
        else:
            return "low"
    
    class Config:
        """Pydantic configuration."""
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
        schema_extra = {
            "example": {
                "prospect": {
                    "id": "linkedin_123456",
                    "name": "John Smith",
                    "title": "CTO",
                    "company": "TechCorp Inc"
                },
                "overall_score": 8.5,
                "budget_score": 9.0,
                "authority_score": 9.5,
                "need_score": 8.0,
                "timeline_score": 7.5,
                "reasoning": "Strong decision maker at growth-stage company with clear automation needs and budget capacity.",
                "recommended_approach": "direct_linkedin_message",
                "next_contact_date": "2024-01-20T10:00:00Z",
                "contact_info": {"email": "john@techcorp.com"},
                "qualification_date": "2024-01-15T10:30:00Z",
                "ai_model_used": "gpt-4",
                "confidence_level": 0.85
            }
        } 