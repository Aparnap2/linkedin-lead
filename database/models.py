"""
SQLAlchemy database models for the LinkedIn AI agency platform.
"""

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class Prospect(Base):
    """Database model for LinkedIn prospects."""
    
    __tablename__ = "prospects"
    
    id = Column(Integer, primary_key=True, index=True)
    linkedin_id = Column(String(255), unique=True, index=True)
    name = Column(String(255), nullable=False)
    title = Column(String(500), nullable=False)
    company = Column(String(255), nullable=False)
    profile_url = Column(String(500), nullable=False)
    industry = Column(String(255))
    company_size = Column(String(50))
    location = Column(String(255))
    premium_account = Column(Boolean, default=False)
    connection_degree = Column(String(20))
    recent_activity = Column(JSON)
    buying_signals = Column(JSON)
    contact_info = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    qualifications = relationship("Qualification", back_populates="prospect")
    proposals = relationship("Proposal", back_populates="prospect")


class Qualification(Base):
    """Database model for prospect qualifications."""
    
    __tablename__ = "qualifications"
    
    id = Column(Integer, primary_key=True, index=True)
    prospect_id = Column(Integer, ForeignKey("prospects.id"))
    overall_score = Column(Float, nullable=False)
    budget_score = Column(Float, nullable=False)
    authority_score = Column(Float, nullable=False)
    need_score = Column(Float, nullable=False)
    timeline_score = Column(Float, nullable=False)
    reasoning = Column(Text, nullable=False)
    recommended_approach = Column(String(100), nullable=False)
    next_contact_date = Column(DateTime)
    contact_info = Column(JSON)
    ai_model_used = Column(String(100))
    confidence_level = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    prospect = relationship("Prospect", back_populates="qualifications")
    proposals = relationship("Proposal", back_populates="qualification")


class Proposal(Base):
    """Database model for generated proposals."""
    
    __tablename__ = "proposals"
    
    id = Column(Integer, primary_key=True, index=True)
    proposal_id = Column(String(100), unique=True, index=True)
    prospect_id = Column(Integer, ForeignKey("prospects.id"))
    qualification_id = Column(Integer, ForeignKey("qualifications.id"))
    solution_architecture = Column(JSON)
    pricing_structure = Column(JSON)
    timeline_weeks = Column(Integer, nullable=False)
    total_cost = Column(Float, nullable=False)
    deliverables = Column(JSON)
    proposal_document = Column(Text)
    status = Column(String(50), default="draft")
    ai_model_used = Column(String(100))
    customization_level = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    prospect = relationship("Prospect", back_populates="proposals")
    qualification = relationship("Qualification", back_populates="proposals")


class WorkflowSession(Base):
    """Database model for workflow sessions."""
    
    __tablename__ = "workflow_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(255), unique=True, index=True)
    user_id = Column(String(255))
    search_criteria = Column(JSON)
    current_stage = Column(String(100), default="initialization")
    workflow_start_time = Column(DateTime, default=datetime.utcnow)
    last_activity = Column(DateTime, default=datetime.utcnow)
    error_log = Column(JSON)
    warnings = Column(JSON)
    performance_metrics = Column(JSON)
    config = Column(JSON)
    rate_limits = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Outreach(Base):
    """Database model for outreach messages."""
    
    __tablename__ = "outreach"
    
    id = Column(Integer, primary_key=True, index=True)
    prospect_id = Column(Integer, ForeignKey("prospects.id"))
    proposal_id = Column(Integer, ForeignKey("proposals.id"))
    message_type = Column(String(50), nullable=False)  # linkedin_message, email, etc.
    message_content = Column(Text, nullable=False)
    status = Column(String(50), default="sent")  # sent, delivered, read, responded
    sent_at = Column(DateTime, default=datetime.utcnow)
    response_received_at = Column(DateTime)
    response_content = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)


class Conversation(Base):
    """Database model for ongoing conversations."""
    
    __tablename__ = "conversations"
    
    id = Column(Integer, primary_key=True, index=True)
    prospect_id = Column(Integer, ForeignKey("prospects.id"))
    outreach_id = Column(Integer, ForeignKey("outreach.id"))
    conversation_id = Column(String(255), unique=True, index=True)
    status = Column(String(50), default="active")  # active, closed, archived
    messages = Column(JSON)  # Array of message objects
    ai_agent_handling = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow) 