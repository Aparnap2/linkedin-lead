-- Database initialization script for LinkedIn AI Agency Platform

-- Create database if it doesn't exist
CREATE DATABASE IF NOT EXISTS linkedflow;

-- Use the database
\c linkedflow;

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create tables (these will be created by SQLAlchemy, but here for reference)

-- Prospects table
CREATE TABLE IF NOT EXISTS prospects (
    id SERIAL PRIMARY KEY,
    linkedin_id VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    title VARCHAR(500) NOT NULL,
    company VARCHAR(255) NOT NULL,
    profile_url VARCHAR(500) NOT NULL,
    industry VARCHAR(255),
    company_size VARCHAR(50),
    location VARCHAR(255),
    premium_account BOOLEAN DEFAULT FALSE,
    connection_degree VARCHAR(20),
    recent_activity JSONB,
    buying_signals JSONB,
    contact_info JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Qualifications table
CREATE TABLE IF NOT EXISTS qualifications (
    id SERIAL PRIMARY KEY,
    prospect_id INTEGER REFERENCES prospects(id),
    overall_score FLOAT NOT NULL,
    budget_score FLOAT NOT NULL,
    authority_score FLOAT NOT NULL,
    need_score FLOAT NOT NULL,
    timeline_score FLOAT NOT NULL,
    reasoning TEXT NOT NULL,
    recommended_approach VARCHAR(100) NOT NULL,
    next_contact_date TIMESTAMP,
    contact_info JSONB,
    ai_model_used VARCHAR(100),
    confidence_level FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Proposals table
CREATE TABLE IF NOT EXISTS proposals (
    id SERIAL PRIMARY KEY,
    proposal_id VARCHAR(100) UNIQUE NOT NULL,
    prospect_id INTEGER REFERENCES prospects(id),
    qualification_id INTEGER REFERENCES qualifications(id),
    solution_architecture JSONB,
    pricing_structure JSONB,
    timeline_weeks INTEGER NOT NULL,
    total_cost FLOAT NOT NULL,
    deliverables JSONB,
    proposal_document TEXT,
    status VARCHAR(50) DEFAULT 'draft',
    ai_model_used VARCHAR(100),
    customization_level VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Workflow sessions table
CREATE TABLE IF NOT EXISTS workflow_sessions (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(255) UNIQUE NOT NULL,
    user_id VARCHAR(255),
    search_criteria JSONB,
    current_stage VARCHAR(100) DEFAULT 'initialization',
    workflow_start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    error_log JSONB,
    warnings JSONB,
    performance_metrics JSONB,
    config JSONB,
    rate_limits JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Outreach table
CREATE TABLE IF NOT EXISTS outreach (
    id SERIAL PRIMARY KEY,
    prospect_id INTEGER REFERENCES prospects(id),
    proposal_id INTEGER REFERENCES proposals(id),
    message_type VARCHAR(50) NOT NULL,
    message_content TEXT NOT NULL,
    status VARCHAR(50) DEFAULT 'sent',
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    response_received_at TIMESTAMP,
    response_content TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Conversations table
CREATE TABLE IF NOT EXISTS conversations (
    id SERIAL PRIMARY KEY,
    prospect_id INTEGER REFERENCES prospects(id),
    outreach_id INTEGER REFERENCES outreach(id),
    conversation_id VARCHAR(255) UNIQUE NOT NULL,
    status VARCHAR(50) DEFAULT 'active',
    messages JSONB,
    ai_agent_handling VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_prospects_linkedin_id ON prospects(linkedin_id);
CREATE INDEX IF NOT EXISTS idx_prospects_company ON prospects(company);
CREATE INDEX IF NOT EXISTS idx_prospects_industry ON prospects(industry);
CREATE INDEX IF NOT EXISTS idx_qualifications_prospect_id ON qualifications(prospect_id);
CREATE INDEX IF NOT EXISTS idx_qualifications_overall_score ON qualifications(overall_score);
CREATE INDEX IF NOT EXISTS idx_proposals_proposal_id ON proposals(proposal_id);
CREATE INDEX IF NOT EXISTS idx_proposals_prospect_id ON proposals(prospect_id);
CREATE INDEX IF NOT EXISTS idx_proposals_status ON proposals(status);
CREATE INDEX IF NOT EXISTS idx_workflow_sessions_session_id ON workflow_sessions(session_id);
CREATE INDEX IF NOT EXISTS idx_outreach_prospect_id ON outreach(prospect_id);
CREATE INDEX IF NOT EXISTS idx_outreach_status ON outreach(status);
CREATE INDEX IF NOT EXISTS idx_conversations_conversation_id ON conversations(conversation_id);
CREATE INDEX IF NOT EXISTS idx_conversations_status ON conversations(status);

-- Create a function to update the updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers to automatically update updated_at
CREATE TRIGGER update_prospects_updated_at BEFORE UPDATE ON prospects
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_proposals_updated_at BEFORE UPDATE ON proposals
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_workflow_sessions_updated_at BEFORE UPDATE ON workflow_sessions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_conversations_updated_at BEFORE UPDATE ON conversations
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Insert sample data for testing (optional)
-- INSERT INTO prospects (linkedin_id, name, title, company, profile_url, industry, company_size, location)
-- VALUES 
--     ('linkedin_123456', 'John Smith', 'CTO', 'TechCorp Inc', 'https://www.linkedin.com/in/johnsmith', 'Technology', '51-200', 'San Francisco, CA'),
--     ('linkedin_789012', 'Jane Doe', 'CEO', 'StartupXYZ', 'https://www.linkedin.com/in/janedoe', 'Technology', '11-50', 'New York, NY');

-- Grant permissions (adjust as needed for your setup)
-- GRANT ALL PRIVILEGES ON DATABASE linkedflow TO linkedflow_user;
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO linkedflow_user;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO linkedflow_user; 