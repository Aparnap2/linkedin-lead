"""
Pydantic models for type-safe data handling across the LinkedIn AI agency platform.
"""

from .prospect import LinkedInProspect
from .qualification import QualificationResult
from .proposal import ProposalData
from .state import LinkedInAgencyState

__all__ = [
    "LinkedInProspect",
    "QualificationResult", 
    "ProposalData",
    "LinkedInAgencyState"
] 