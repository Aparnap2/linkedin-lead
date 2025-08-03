"""
Tests for the AI Qualification Engine.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock
from models.prospect import LinkedInProspect
from models.qualification import QualificationResult
from agents.qualification_engine import AIQualificationEngine


@pytest.fixture
def sample_prospect():
    """Create a sample prospect for testing."""
    return LinkedInProspect(
        id="test_123",
        name="John Smith",
        title="CTO",
        company="TestCorp Inc",
        profile_url="https://www.linkedin.com/in/johnsmith",
        industry="Technology",
        company_size="51-200",
        location="San Francisco, CA"
    )


@pytest.fixture
def mock_openai_client():
    """Create a mock OpenAI client."""
    client = AsyncMock()
    client.chat.completions.create.return_value = MagicMock(
        choices=[MagicMock(message=MagicMock(content='{"overall_score": 8.5, "budget_score": 9.0, "authority_score": 9.5, "need_score": 8.0, "timeline_score": 7.5, "reasoning": "Test reasoning", "recommended_approach": "direct_linkedin_message"}'))]
    )
    return client


@pytest.mark.asyncio
async def test_qualify_prospect(sample_prospect, mock_openai_client):
    """Test prospect qualification."""
    engine = AIQualificationEngine(mock_openai_client)
    
    # Mock state
    state = MagicMock()
    state.add_error = MagicMock()
    
    result = await engine._qualify_prospect(sample_prospect, state)
    
    assert result is not None
    assert isinstance(result, QualificationResult)
    assert result.prospect == sample_prospect
    assert result.overall_score == 8.5
    assert result.budget_score == 9.0
    assert result.authority_score == 9.5


@pytest.mark.asyncio
async def test_qualify_prospects(sample_prospect, mock_openai_client):
    """Test batch prospect qualification."""
    engine = AIQualificationEngine(mock_openai_client)
    
    # Mock state with prospects
    state = MagicMock()
    state.validated_prospects = [sample_prospect]
    state.qualified_leads = []
    state.disqualified_prospects = []
    state.add_error = MagicMock()
    state.update_stage = MagicMock()
    
    result_state = await engine.qualify_prospects(state)
    
    assert len(result_state.qualified_leads) == 1
    assert result_state.qualified_leads[0].prospect == sample_prospect 