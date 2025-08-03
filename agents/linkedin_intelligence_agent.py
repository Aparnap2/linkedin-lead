"""
LinkedIn Intelligence Agent for prospect discovery and enrichment.
"""

import asyncio
import json
import logging
from typing import List, Dict, Optional
from datetime import datetime

from crawl4ai import WebCrawler
from crawl4ai.extraction_strategy import LLMExtractionStrategy
import openai

from models.state import LinkedInAgencyState
from models.prospect import LinkedInProspect
from config.settings import settings
from utils.linkedin_api import LinkedInAPIClient


class LinkedInIntelligenceAgent:
    """LinkedIn Intelligence Agent for prospect discovery and enrichment."""
    
    def __init__(self, config: Dict = None):
        """Initialize the LinkedIn Intelligence Agent."""
        self.config = config or {}
        self.logger = logging.getLogger(__name__)
        
        # Initialize Crawl4AI
        self.crawler = WebCrawler(
            headless=True,
            verbose=True,
            always_by_pass_cache=True
        )
        
        # Initialize LinkedIn API client
        self.linkedin_api = LinkedInAPIClient(
            api_key=settings.linkedin_api_key,
            client_id=settings.linkedin_client_id,
            client_secret=settings.linkedin_client_secret
        )
        
        # Initialize OpenAI client
        self.openai_client = openai.AsyncOpenAI(api_key=settings.openai_api_key)
        
        # AI extraction strategy for complex data
        self.extraction_strategy = LLMExtractionStrategy(
            provider="openai/gpt-4",
            api_token=settings.openai_api_key,
            schema=self._get_extraction_schema(),
            instruction=self._get_extraction_instruction()
        )
    
    def _get_extraction_schema(self) -> Dict:
        """Get the extraction schema for LinkedIn profiles."""
        return {
            "type": "object",
            "properties": {
                "prospects": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string"},
                            "title": {"type": "string"},
                            "company": {"type": "string"},
                            "industry": {"type": "string"},
                            "company_size": {"type": "string"},
                            "location": {"type": "string"},
                            "recent_activity": {"type": "array", "items": {"type": "string"}},
                            "buying_signals": {"type": "array", "items": {"type": "string"}},
                            "contact_info": {"type": "object"},
                            "premium_account": {"type": "boolean"},
                            "connection_degree": {"type": "string"}
                        },
                        "required": ["name", "title", "company"]
                    }
                }
            }
        }
    
    def _get_extraction_instruction(self) -> str:
        """Get the extraction instruction for LinkedIn profiles."""
        return """
        Extract LinkedIn prospect information with focus on:
        1. AI automation buying signals and pain points
        2. Decision-maker indicators and authority level
        3. Company growth stage and automation needs
        4. Recent activity that suggests automation interest
        5. Contact information when available
        6. Company size and industry classification
        
        Focus on prospects who show signs of needing automation solutions.
        """
    
    async def discover_prospects(self, state: LinkedInAgencyState) -> LinkedInAgencyState:
        """
        Discover and enrich prospects using LinkedIn API + Crawl4AI.
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with discovered prospects
        """
        try:
            self.logger.info("Starting prospect discovery...")
            state.update_stage("prospect_discovery")
            
            # Step 1: Use LinkedIn API for company search
            companies = await self._search_companies(state.search_criteria)
            
            # Step 2: Discover prospects from companies
            all_prospects = []
            
            for company in companies[:20]:  # Limit to prevent API exhaustion
                try:
                    prospects = await self._discover_company_prospects(company, state)
                    all_prospects.extend(prospects)
                    
                    # Rate limiting
                    await asyncio.sleep(1)
                    
                except Exception as e:
                    state.add_error(f"Error processing company {company.get('name', 'Unknown')}: {e}")
                    continue
            
            # Step 3: Validate and enrich prospects
            validated_prospects = await self._validate_and_enrich_prospects(all_prospects, state)
            
            # Update state
            state.validated_prospects = validated_prospects
            state.update_stage("prospects_discovered")
            
            self.logger.info(f"Discovered {len(validated_prospects)} validated prospects")
            
        except Exception as e:
            state.add_error(f"Critical error in prospect discovery: {e}")
            state.update_stage("error")
            self.logger.error(f"Prospect discovery failed: {e}")
        
        return state
    
    async def _search_companies(self, search_criteria: Dict) -> List[Dict]:
        """Search for companies using LinkedIn API."""
        try:
            companies = await self.linkedin_api.search_companies(
                keywords=search_criteria.get('industry_keywords', 'AI automation'),
                location=search_criteria.get('location'),
                company_size=search_criteria.get('company_size')
            )
            return companies
        except Exception as e:
            self.logger.error(f"Company search failed: {e}")
            return []
    
    async def _discover_company_prospects(self, company: Dict, state: LinkedInAgencyState) -> List[LinkedInProspect]:
        """Discover prospects from a specific company."""
        prospects = []
        
        try:
            # Get company employees via API
            employees = await self.linkedin_api.get_company_employees(
                company.get('id'),
                title_keywords=state.search_criteria.get('decision_maker_titles', ['CEO', 'Founder', 'CTO', 'VP'])
            )
            
            # Enrich each employee with Crawl4AI
            for employee in employees:
                try:
                    enriched_data = await self._enrich_with_crawl4ai(employee.get('profile_url'))
                    
                    # Create prospect object
                    prospect = LinkedInProspect(
                        id=employee.get('id'),
                        name=f"{employee.get('firstName', '')} {employee.get('lastName', '')}",
                        title=employee.get('headline', ''),
                        company=company.get('name', ''),
                        profile_url=employee.get('publicProfileUrl', ''),
                        industry=company.get('industry', 'Unknown'),
                        company_size=self._map_company_size(company),
                        location=employee.get('location', 'Unknown'),
                        recent_activity=enriched_data.get('recent_activity', []),
                        buying_signals=enriched_data.get('buying_signals', []),
                        contact_info=enriched_data.get('contact_info', {}),
                        premium_account=employee.get('premium', False),
                        connection_degree=employee.get('connectionDegree', '2nd')
                    )
                    
                    prospects.append(prospect)
                    
                except Exception as e:
                    state.add_error(f"Error enriching prospect {employee.get('id')}: {e}")
                    continue
                    
        except Exception as e:
            state.add_error(f"Error discovering prospects for company {company.get('name')}: {e}")
        
        return prospects
    
    async def _enrich_with_crawl4ai(self, profile_url: str) -> Dict:
        """Enrich prospect data using Crawl4AI."""
        try:
            result = await self.crawler.arun(
                url=profile_url,
                extraction_strategy=self.extraction_strategy,
                bypass_cache=True
            )
            
            extracted_data = json.loads(result.extracted_content)
            return extracted_data.get('prospects', [{}])[0]
            
        except Exception as e:
            self.logger.warning(f"Crawl4AI enrichment failed for {profile_url}: {e}")
            return {
                "recent_activity": [],
                "buying_signals": [],
                "contact_info": {}
            }
    
    async def _validate_and_enrich_prospects(self, prospects: List[LinkedInProspect], state: LinkedInAgencyState) -> List[LinkedInProspect]:
        """Validate and enrich prospect data."""
        validated_prospects = []
        
        for prospect in prospects:
            try:
                # Additional validation and enrichment
                enriched_prospect = await self._enrich_prospect_data(prospect)
                validated_prospects.append(enriched_prospect)
                
            except Exception as e:
                state.add_error(f"Validation error for prospect {prospect.id}: {e}")
                continue
        
        return validated_prospects
    
    async def _enrich_prospect_data(self, prospect: LinkedInProspect) -> LinkedInProspect:
        """Enrich prospect data with additional information."""
        # Add AI-powered insights
        insights = await self._generate_prospect_insights(prospect)
        
        # Update prospect with insights
        prospect.buying_signals.extend(insights.get('buying_signals', []))
        prospect.recent_activity.extend(insights.get('recent_activity', []))
        
        return prospect
    
    async def _generate_prospect_insights(self, prospect: LinkedInProspect) -> Dict:
        """Generate AI-powered insights about the prospect."""
        try:
            prompt = f"""
            Analyze this LinkedIn prospect for AI automation services:
            
            Name: {prospect.name}
            Title: {prospect.title}
            Company: {prospect.company} ({prospect.company_size} employees)
            Industry: {prospect.industry}
            Recent Activity: {prospect.recent_activity}
            
            Identify:
            1. AI automation buying signals
            2. Pain points that automation could solve
            3. Decision-making authority indicators
            4. Growth stage indicators
            
            Return JSON:
            {{
                "buying_signals": ["signal1", "signal2"],
                "recent_activity": ["activity1", "activity2"],
                "pain_points": ["pain1", "pain2"],
                "authority_level": "high/medium/low",
                "growth_stage": "startup/growth/enterprise"
            }}
            """
            
            response = await self.openai_client.chat.completions.create(
                model=settings.default_ai_model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            self.logger.error(f"Error generating insights for {prospect.name}: {e}")
            return {"buying_signals": [], "recent_activity": []}
    
    def _map_company_size(self, company: Dict) -> str:
        """Map company size from LinkedIn data to standardized categories."""
        size_mapping = {
            'A': '1-10',
            'B': '11-50', 
            'C': '51-200',
            'D': '201-500',
            'E': '501-1000',
            'F': '1001+'
        }
        
        return size_mapping.get(company.get('size'), 'Unknown') 