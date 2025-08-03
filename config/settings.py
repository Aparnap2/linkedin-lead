"""
Application settings and configuration management.
"""

from pydantic_settings import BaseSettings
from typing import List, Optional
import os


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # Application
    app_name: str = "LinkedFlow AI Agency Platform"
    environment: str = "development"
    debug: bool = False
    log_level: str = "INFO"
    
    # API Keys
    openai_api_key: str
    anthropic_api_key: Optional[str] = None
    linkedin_api_key: Optional[str] = None
    linkedin_client_id: Optional[str] = None
    linkedin_client_secret: Optional[str] = None
    
    # Database
    postgres_url: str = "postgresql://user:pass@localhost:5432/linkedflow"
    redis_url: str = "redis://localhost:6379"
    
    # LinkedIn Configuration
    max_prospects_per_day: int = 100
    qualification_threshold: float = 7.0
    proposal_generation_limit: int = 5
    
    # Rate Limiting
    linkedin_rate_limit_per_hour: int = 100
    openai_rate_limit_per_minute: int = 60
    
    # Email Configuration
    smtp_host: Optional[str] = None
    smtp_port: int = 587
    smtp_username: Optional[str] = None
    smtp_password: Optional[str] = None
    
    # Twilio Configuration
    twilio_account_sid: Optional[str] = None
    twilio_auth_token: Optional[str] = None
    twilio_phone_number: Optional[str] = None
    
    # Security
    secret_key: str = "your-secret-key-change-in-production"
    jwt_secret_key: str = "your-jwt-secret-key-change-in-production"
    
    # Monitoring
    prometheus_enabled: bool = True
    flower_port: int = 5555
    
    # File Storage
    upload_dir: str = "./uploads"
    template_dir: str = "./templates"
    
    # External Services
    webhook_url: Optional[str] = None
    
    # AI Model Configuration
    default_ai_model: str = "gpt-4"
    fallback_ai_model: str = "gpt-3.5-turbo"
    max_tokens: int = 4000
    temperature: float = 0.1
    
    # Workflow Configuration
    workflow_timeout_seconds: int = 3600
    max_concurrent_workflows: int = 10
    retry_attempts: int = 3
    retry_delay_seconds: int = 60
    
    # Search Criteria Defaults
    default_industry_keywords: List[str] = ["AI automation", "process automation", "digital transformation"]
    default_locations: List[str] = ["United States", "Canada", "United Kingdom"]
    default_company_sizes: List[str] = ["11-50", "51-200", "201-500"]
    default_decision_maker_titles: List[str] = ["CEO", "Founder", "CTO", "VP", "Director"]
    
    class Config:
        """Pydantic settings configuration."""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
    
    def get_database_url(self) -> str:
        """Get database URL with proper formatting."""
        return self.postgres_url
    
    def get_redis_url(self) -> str:
        """Get Redis URL with proper formatting."""
        return self.redis_url
    
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.environment.lower() == "production"
    
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.environment.lower() == "development"
    
    def get_ai_model_config(self) -> dict:
        """Get AI model configuration."""
        return {
            "default_model": self.default_ai_model,
            "fallback_model": self.fallback_ai_model,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature
        }
    
    def get_search_criteria(self) -> dict:
        """Get default search criteria."""
        return {
            "industry_keywords": self.default_industry_keywords,
            "locations": self.default_locations,
            "company_sizes": self.default_company_sizes,
            "decision_maker_titles": self.default_decision_maker_titles
        }
    
    def validate_settings(self) -> List[str]:
        """Validate required settings and return any errors."""
        errors = []
        
        if not self.openai_api_key:
            errors.append("OPENAI_API_KEY is required")
        
        if self.is_production():
            if self.secret_key == "your-secret-key-change-in-production":
                errors.append("SECRET_KEY must be changed in production")
            
            if self.jwt_secret_key == "your-jwt-secret-key-change-in-production":
                errors.append("JWT_SECRET_KEY must be changed in production")
        
        return errors


# Global settings instance
settings = Settings() 