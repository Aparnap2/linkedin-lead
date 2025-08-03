"""
Helper utility functions for the LinkedIn AI agency platform.
"""

import uuid
from datetime import datetime
from typing import Optional


def generate_proposal_id() -> str:
    """Generate a unique proposal ID."""
    timestamp = datetime.now().strftime("%Y%m%d")
    unique_id = str(uuid.uuid4())[:8]
    return f"PROP-{timestamp}-{unique_id}"


def format_currency(amount: float, currency: str = "USD") -> str:
    """Format currency amount."""
    if currency == "USD":
        return f"${amount:,.2f}"
    elif currency == "EUR":
        return f"€{amount:,.2f}"
    elif currency == "GBP":
        return f"£{amount:,.2f}"
    else:
        return f"{amount:,.2f} {currency}"


def validate_email(email: str) -> bool:
    """Validate email format."""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def sanitize_text(text: str, max_length: Optional[int] = None) -> str:
    """Sanitize text input."""
    if not text:
        return ""
    
    # Remove extra whitespace
    text = " ".join(text.split())
    
    # Truncate if needed
    if max_length and len(text) > max_length:
        text = text[:max_length-3] + "..."
    
    return text


def calculate_roi(initial_investment: float, returns: float) -> float:
    """Calculate ROI percentage."""
    if initial_investment == 0:
        return 0.0
    return ((returns - initial_investment) / initial_investment) * 100


def estimate_project_timeline(complexity: str, team_size: int = 1) -> int:
    """Estimate project timeline in weeks."""
    base_timelines = {
        "simple": 2,
        "medium": 4,
        "complex": 8,
        "enterprise": 12
    }
    
    base_weeks = base_timelines.get(complexity.lower(), 4)
    return max(1, base_weeks // team_size) 