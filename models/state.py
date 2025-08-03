"""
LangGraph state management for the LinkedIn AI agency workflow.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime
from .prospect import LinkedInProspect
from .qualification import QualificationResult
from .proposal import ProposalData


class LinkedInAgencyState(BaseModel):
    """State management for the LinkedIn AI agency workflow."""
    
    # Search and discovery
    search_criteria: Dict = Field(default_factory=dict, description="LinkedIn search criteria")
    raw_prospects: List[Dict] = Field(default_factory=list, description="Raw prospect data from LinkedIn")
    validated_prospects: List[LinkedInProspect] = Field(default_factory=list, description="Validated prospect objects")
    
    # Qualification and scoring
    qualified_leads: List[QualificationResult] = Field(default_factory=list, description="AI-qualified leads")
    disqualified_prospects: List[Dict] = Field(default_factory=list, description="Prospects that didn't qualify")
    
    # Proposal generation
    proposals_generated: List[ProposalData] = Field(default_factory=list, description="Generated proposals")
    proposals_sent: List[Dict] = Field(default_factory=list, description="Sent proposal tracking")
    
    # Outreach and communication
    outreach_sent: List[Dict] = Field(default_factory=list, description="Outreach messages sent")
    responses_received: List[Dict] = Field(default_factory=list, description="Prospect responses")
    conversations_active: List[Dict] = Field(default_factory=list, description="Active conversations")
    
    # Workflow state
    current_stage: str = Field(default="initialization", description="Current workflow stage")
    workflow_start_time: datetime = Field(default_factory=datetime.now, description="Workflow start timestamp")
    last_activity: datetime = Field(default_factory=datetime.now, description="Last activity timestamp")
    
    # Error handling and monitoring
    error_log: List[str] = Field(default_factory=list, description="Error messages")
    warnings: List[str] = Field(default_factory=list, description="Warning messages")
    performance_metrics: Dict = Field(default_factory=dict, description="Performance tracking")
    
    # Configuration and settings
    config: Dict = Field(default_factory=dict, description="Workflow configuration")
    rate_limits: Dict = Field(default_factory=dict, description="API rate limit tracking")
    
    # Session management
    session_id: str = Field(default="", description="Unique session identifier")
    user_id: Optional[str] = Field(None, description="User identifier")
    
    def add_prospect(self, prospect: LinkedInProspect) -> None:
        """Add a validated prospect to the state."""
        self.validated_prospects.append(prospect)
        self.last_activity = datetime.now()
    
    def add_qualified_lead(self, qualification: QualificationResult) -> None:
        """Add a qualified lead to the state."""
        self.qualified_leads.append(qualification)
        self.last_activity = datetime.now()
    
    def add_proposal(self, proposal: ProposalData) -> None:
        """Add a generated proposal to the state."""
        self.proposals_generated.append(proposal)
        self.last_activity = datetime.now()
    
    def add_error(self, error_message: str) -> None:
        """Add an error message to the log."""
        timestamp = datetime.now().isoformat()
        self.error_log.append(f"[{timestamp}] {error_message}")
        self.last_activity = datetime.now()
    
    def add_warning(self, warning_message: str) -> None:
        """Add a warning message to the log."""
        timestamp = datetime.now().isoformat()
        self.warnings.append(f"[{timestamp}] {warning_message}")
        self.last_activity = datetime.now()
    
    def update_stage(self, new_stage: str) -> None:
        """Update the current workflow stage."""
        self.current_stage = new_stage
        self.last_activity = datetime.now()
    
    def get_prospects_count(self) -> int:
        """Get the total number of prospects."""
        return len(self.validated_prospects)
    
    def get_qualified_leads_count(self) -> int:
        """Get the total number of qualified leads."""
        return len(self.qualified_leads)
    
    def get_proposals_count(self) -> int:
        """Get the total number of proposals generated."""
        return len(self.proposals_generated)
    
    def get_high_priority_leads(self) -> List[QualificationResult]:
        """Get high-priority qualified leads."""
        return [lead for lead in self.qualified_leads if lead.is_high_priority()]
    
    def get_workflow_duration(self) -> float:
        """Get workflow duration in seconds."""
        return (datetime.now() - self.workflow_start_time).total_seconds()
    
    def is_rate_limited(self, api_name: str) -> bool:
        """Check if an API is currently rate limited."""
        if api_name not in self.rate_limits:
            return False
        
        limit_info = self.rate_limits[api_name]
        reset_time = limit_info.get('reset_time')
        
        if reset_time and datetime.now() < reset_time:
            return True
        
        return False
    
    def update_rate_limit(self, api_name: str, limit_info: Dict) -> None:
        """Update rate limit information for an API."""
        self.rate_limits[api_name] = limit_info
    
    def get_performance_summary(self) -> Dict:
        """Get a summary of workflow performance."""
        return {
            "total_prospects": self.get_prospects_count(),
            "qualified_leads": self.get_qualified_leads_count(),
            "proposals_generated": self.get_proposals_count(),
            "high_priority_leads": len(self.get_high_priority_leads()),
            "workflow_duration_seconds": self.get_workflow_duration(),
            "current_stage": self.current_stage,
            "errors_count": len(self.error_log),
            "warnings_count": len(self.warnings),
            "last_activity": self.last_activity.isoformat()
        }
    
    def can_proceed_to_next_stage(self) -> bool:
        """Check if workflow can proceed to next stage."""
        if self.current_stage == "initialization":
            return True
        elif self.current_stage == "prospect_discovery":
            return self.get_prospects_count() > 0
        elif self.current_stage == "qualification":
            return self.get_qualified_leads_count() > 0
        elif self.current_stage == "proposal_generation":
            return self.get_proposals_count() > 0
        else:
            return True
    
    class Config:
        """Pydantic configuration."""
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
        schema_extra = {
            "example": {
                "search_criteria": {
                    "industry_keywords": "AI automation",
                    "location": "United States",
                    "company_size": ["11-50", "51-200"]
                },
                "current_stage": "qualification",
                "validated_prospects": [],
                "qualified_leads": [],
                "proposals_generated": [],
                "error_log": [],
                "session_id": "session_123",
                "workflow_start_time": "2024-01-15T10:00:00Z"
            }
        } 