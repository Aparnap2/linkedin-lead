"""
Proposal data model for AI-generated business proposals.
"""

from pydantic import BaseModel, Field, validator
from typing import List, Dict, Optional
from datetime import datetime
from .prospect import LinkedInProspect
from .qualification import QualificationResult


class ProposalData(BaseModel):
    """AI-generated proposal with comprehensive business details."""
    
    prospect: LinkedInProspect = Field(..., description="The prospect receiving the proposal")
    qualification: QualificationResult = Field(..., description="Qualification data used for proposal")
    solution_architecture: Dict = Field(default_factory=dict, description="AI solution architecture")
    pricing_structure: Dict = Field(default_factory=dict, description="Pricing breakdown")
    timeline_weeks: int = Field(..., ge=1, le=26, description="Implementation timeline in weeks")
    total_cost: float = Field(..., ge=500.0, le=100000.0, description="Total project cost")
    deliverables: List[str] = Field(default_factory=list, description="Project deliverables")
    proposal_document: Optional[str] = Field(None, description="Generated proposal document content")
    proposal_id: str = Field(..., description="Unique proposal identifier")
    created_date: datetime = Field(default_factory=datetime.now, description="Proposal creation date")
    status: str = Field(default="draft", description="Proposal status")
    ai_model_used: str = Field(default="gpt-4", description="AI model used for generation")
    customization_level: str = Field(default="high", description="Level of customization")
    
    @validator('total_cost')
    def validate_total_cost(cls, v):
        """Validate total cost range."""
        if not 500.0 <= v <= 100000.0:
            raise ValueError(f'Total cost must be between $500 and $100,000, got ${v}')
        return round(v, 2)
    
    @validator('timeline_weeks')
    def validate_timeline(cls, v):
        """Validate timeline range."""
        if not 1 <= v <= 26:
            raise ValueError(f'Timeline must be between 1 and 26 weeks, got {v}')
        return v
    
    @validator('status')
    def validate_status(cls, v):
        """Validate proposal status."""
        valid_statuses = ['draft', 'sent', 'reviewed', 'accepted', 'rejected', 'expired']
        if v not in valid_statuses:
            raise ValueError(f'Invalid status: {v}. Must be one of {valid_statuses}')
        return v
    
    @validator('customization_level')
    def validate_customization(cls, v):
        """Validate customization level."""
        valid_levels = ['low', 'medium', 'high', 'premium']
        if v not in valid_levels:
            raise ValueError(f'Invalid customization level: {v}. Must be one of {valid_levels}')
        return v
    
    @validator('deliverables')
    def validate_deliverables(cls, v):
        """Validate deliverables list."""
        if not v:
            raise ValueError('At least one deliverable must be specified')
        return v
    
    def get_roi_estimate(self) -> float:
        """Calculate estimated ROI based on solution value."""
        # Simple ROI calculation - can be enhanced with more sophisticated logic
        base_multiplier = 3.0  # 3x ROI is typical for automation projects
        return round(self.total_cost * base_multiplier, 2)
    
    def get_monthly_savings(self) -> float:
        """Calculate estimated monthly savings."""
        # Estimate monthly savings based on company size and solution type
        company_size_multiplier = {
            '1-10': 0.5,
            '11-50': 1.0,
            '51-200': 2.0,
            '201-500': 3.0,
            '501-1000': 4.0,
            '1001+': 5.0
        }
        
        multiplier = company_size_multiplier.get(self.prospect.company_size, 1.0)
        return round(self.total_cost * 0.1 * multiplier, 2)  # 10% of project cost per month
    
    def is_high_value(self) -> bool:
        """Check if this is a high-value proposal."""
        return self.total_cost >= 10000.0
    
    def get_urgency_level(self) -> str:
        """Get urgency level based on qualification and timeline."""
        if self.qualification.timeline_score >= 8.0:
            return "urgent"
        elif self.qualification.timeline_score >= 6.0:
            return "moderate"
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
                "qualification": {
                    "overall_score": 8.5,
                    "budget_score": 9.0,
                    "authority_score": 9.5
                },
                "solution_architecture": {
                    "components": ["AI Chatbot", "Process Automation", "Analytics Dashboard"],
                    "integrations": ["Slack", "Salesforce", "Zapier"]
                },
                "pricing_structure": {
                    "development": 15000.0,
                    "integration": 5000.0,
                    "training": 2000.0,
                    "support": 3000.0
                },
                "timeline_weeks": 8,
                "total_cost": 25000.0,
                "deliverables": [
                    "Custom AI automation solution",
                    "Integration with existing systems",
                    "Team training and documentation",
                    "3 months of support"
                ],
                "proposal_id": "PROP-2024-001",
                "status": "draft",
                "ai_model_used": "gpt-4",
                "customization_level": "high"
            }
        } 