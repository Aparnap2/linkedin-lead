"""
LinkedIn Prospect data model with comprehensive validation.
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import datetime
import re


class LinkedInProspect(BaseModel):
    """LinkedIn prospect with comprehensive validation and enrichment."""
    
    id: str = Field(..., description="Unique identifier for the prospect")
    name: str = Field(..., min_length=2, max_length=100, description="Full name of the prospect")
    title: str = Field(..., min_length=3, max_length=200, description="Job title/position")
    company: str = Field(..., min_length=2, max_length=100, description="Company name")
    profile_url: str = Field(..., description="LinkedIn profile URL")
    industry: str = Field(default="Unknown", description="Industry sector")
    company_size: str = Field(default="Unknown", description="Company size category")
    location: str = Field(default="Unknown", description="Geographic location")
    premium_account: bool = Field(default=False, description="LinkedIn premium account status")
    connection_degree: str = Field(default="2nd", description="Connection degree on LinkedIn")
    recent_activity: List[str] = Field(default_factory=list, description="Recent LinkedIn activity")
    buying_signals: List[str] = Field(default_factory=list, description="AI automation buying signals")
    contact_info: dict = Field(default_factory=dict, description="Contact information")
    last_updated: datetime = Field(default_factory=datetime.now, description="Last data update timestamp")
    
    @validator('profile_url')
    def validate_profile_url(cls, v):
        """Validate LinkedIn profile URL format."""
        if not re.match(r'https://www\.linkedin\.com/in/.*', v):
            raise ValueError('Invalid LinkedIn profile URL format')
        return v
    
    @validator('company_size')
    def validate_company_size(cls, v):
        """Validate company size categories."""
        valid_sizes = ['1-10', '11-50', '51-200', '201-500', '501-1000', '1001+', 'Unknown']
        if v not in valid_sizes:
            raise ValueError(f'Invalid company size: {v}. Must be one of {valid_sizes}')
        return v
    
    @validator('connection_degree')
    def validate_connection_degree(cls, v):
        """Validate LinkedIn connection degree."""
        valid_degrees = ['1st', '2nd', '3rd+']
        if v not in valid_degrees:
            raise ValueError(f'Invalid connection degree: {v}. Must be one of {valid_degrees}')
        return v
    
    @validator('name')
    def validate_name(cls, v):
        """Validate prospect name format."""
        if not re.match(r'^[a-zA-Z\s\-\.]+$', v):
            raise ValueError('Name contains invalid characters')
        return v.strip()
    
    class Config:
        """Pydantic configuration."""
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
        schema_extra = {
            "example": {
                "id": "linkedin_123456",
                "name": "John Smith",
                "title": "Chief Technology Officer",
                "company": "TechCorp Inc",
                "profile_url": "https://www.linkedin.com/in/johnsmith",
                "industry": "Technology",
                "company_size": "51-200",
                "location": "San Francisco, CA",
                "premium_account": True,
                "connection_degree": "2nd",
                "recent_activity": ["Posted about AI automation", "Liked automation article"],
                "buying_signals": ["Automation pain points", "Growth stage company"],
                "contact_info": {"email": "john@techcorp.com"},
                "last_updated": "2024-01-15T10:30:00Z"
            }
        } 