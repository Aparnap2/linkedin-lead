"""
AI Qualification Engine for intelligent lead scoring and analysis.
"""

import json
import logging
from typing import List, Dict
from datetime import datetime, timedelta
import openai

from models.state import LinkedInAgencyState
from models.qualification import QualificationResult
from models.prospect import LinkedInProspect
from config.settings import settings


class AIQualificationEngine:
    """AI-powered qualification engine for lead scoring."""
    
    def __init__(self, openai_client: openai.AsyncOpenAI = None):
        """Initialize the AI Qualification Engine."""
        self.client = openai_client or openai.AsyncOpenAI(api_key=settings.openai_api_key)
        self.logger = logging.getLogger(__name__)
        
    async def qualify_prospects(self, state: LinkedInAgencyState) -> LinkedInAgencyState:
        """
        AI-powered lead qualification with comprehensive scoring.
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state with qualified leads
        """
        try:
            self.logger.info("Starting AI-powered lead qualification...")
            state.update_stage("qualification")
            
            qualified_leads = []
            
            for prospect in state.validated_prospects:
                try:
                    # AI analysis of prospect fit
                    qualification = await self._qualify_prospect(prospect, state)
                    
                    if qualification and qualification.is_qualified(settings.qualification_threshold):
                        qualified_leads.append(qualification)
                        self.logger.info(f"Qualified prospect: {prospect.name} (Score: {qualification.overall_score})")
                    else:
                        # Track disqualified prospects
                        state.disqualified_prospects.append({
                            "prospect": prospect.dict(),
                            "reason": "Below qualification threshold",
                            "score": qualification.overall_score if qualification else 0.0,
                            "date": datetime.now().isoformat()
                        })
                        
                except Exception as e:
                    state.add_error(f"Qualification error for {prospect.name}: {e}")
                    continue
            
            # Sort qualified leads by score (highest first)
            qualified_leads.sort(key=lambda x: x.overall_score, reverse=True)
            
            # Update state
            state.qualified_leads = qualified_leads
            state.update_stage("leads_qualified")
            
            self.logger.info(f"Qualified {len(qualified_leads)} leads out of {len(state.validated_prospects)} prospects")
            
        except Exception as e:
            state.add_error(f"Critical error in qualification: {e}")
            state.update_stage("error")
            self.logger.error(f"Qualification failed: {e}")
        
        return state
    
    async def _qualify_prospect(self, prospect: LinkedInProspect, state: LinkedInAgencyState) -> QualificationResult:
        """
        Qualify a single prospect using AI analysis.
        
        Args:
            prospect: The prospect to qualify
            state: Current workflow state
            
        Returns:
            Qualification result with scores and reasoning
        """
        try:
            # Create comprehensive qualification prompt
            qualification_prompt = self._create_qualification_prompt(prospect)
            
            # Get AI analysis
            response = await self.client.chat.completions.create(
                model=settings.default_ai_model,
                messages=[{"role": "user", "content": qualification_prompt}],
                temperature=0.1,
                max_tokens=settings.max_tokens
            )
            
            # Parse and validate response
            qualification_data = json.loads(response.choices[0].message.content)
            
            # Create validated qualification result
            qualification = QualificationResult(
                prospect=prospect,
                overall_score=qualification_data['overall_score'],
                budget_score=qualification_data['budget_score'],
                authority_score=qualification_data['authority_score'],
                need_score=qualification_data['need_score'],
                timeline_score=qualification_data['timeline_score'],
                reasoning=qualification_data['reasoning'],
                recommended_approach=qualification_data['recommended_approach'],
                next_contact_date=self._parse_contact_date(qualification_data.get('next_contact_date')),
                contact_info=qualification_data.get('contact_info', {}),
                ai_model_used=settings.default_ai_model,
                confidence_level=qualification_data.get('confidence_level', 0.8)
            )
            
            return qualification
            
        except Exception as e:
            state.add_error(f"Error qualifying prospect {prospect.name}: {e}")
            return None
    
    def _create_qualification_prompt(self, prospect: LinkedInProspect) -> str:
        """Create a comprehensive qualification prompt for AI analysis."""
        return f"""
        Analyze this LinkedIn prospect for AI automation services qualification:
        
        PROSPECT INFORMATION:
        - Name: {prospect.name}
        - Title: {prospect.title}
        - Company: {prospect.company} ({prospect.company_size} employees)
        - Industry: {prospect.industry}
        - Location: {prospect.location}
        - Premium Account: {prospect.premium_account}
        - Connection Degree: {prospect.connection_degree}
        
        RECENT ACTIVITY:
        {chr(10).join(f"- {activity}" for activity in prospect.recent_activity[:5])}
        
        BUYING SIGNALS:
        {chr(10).join(f"- {signal}" for signal in prospect.buying_signals[:5])}
        
        CONTACT INFO:
        {json.dumps(prospect.contact_info, indent=2)}
        
        QUALIFICATION CRITERIA:
        Score each category (0-10) and provide detailed reasoning:
        
        1. BUDGET SCORE: Likelihood they can afford $5K-50K AI automation projects
           - Consider company size, industry, title level
           - Look for growth indicators and funding signals
        
        2. AUTHORITY SCORE: Decision-making power for technology purchases
           - Title indicates C-level, VP, Director, or Founder
           - Company size and role responsibility
           - Connection degree and network influence
        
        3. NEED SCORE: Evidence of automation/efficiency pain points
           - Recent posts about efficiency, scaling, or automation
           - Company growth stage and operational challenges
           - Industry-specific automation opportunities
        
        4. TIMELINE SCORE: Urgency indicators for implementing solutions
           - Recent hiring, expansion, or growth announcements
           - Posts about operational challenges or bottlenecks
           - Company stage and competitive pressures
        
        ADDITIONAL ANALYSIS:
        - Overall score (weighted average of above scores)
        - Detailed reasoning (minimum 100 characters)
        - Recommended outreach approach
        - Suggested next contact timeframe
        - Confidence level in this assessment
        
        Return valid JSON:
        {{
            "overall_score": float,
            "budget_score": float,
            "authority_score": float,
            "need_score": float,
            "timeline_score": float,
            "reasoning": "detailed explanation with specific evidence",
            "recommended_approach": "direct_linkedin_message|email_outreach|phone_call|linkedin_connection_request|referral_introduction|content_engagement|event_networking",
            "next_contact_date": "YYYY-MM-DD or null",
            "contact_info": {{"email": "if_available", "phone": "if_available"}},
            "confidence_level": float
        }}
        
        Focus on prospects who show clear signs of needing and being able to afford AI automation solutions.
        """
    
    def _parse_contact_date(self, date_str: str) -> datetime:
        """Parse contact date from string."""
        if not date_str or date_str.lower() == 'null':
            return None
        
        try:
            # Try different date formats
            for fmt in ['%Y-%m-%d', '%Y-%m-%dT%H:%M:%S', '%Y-%m-%d %H:%M:%S']:
                try:
                    return datetime.strptime(date_str, fmt)
                except ValueError:
                    continue
            
            # If no format matches, return None
            return None
            
        except Exception:
            return None
    
    async def requalify_lead(self, qualification: QualificationResult, new_data: Dict) -> QualificationResult:
        """
        Re-qualify a lead with new information.
        
        Args:
            qualification: Existing qualification
            new_data: New prospect data
            
        Returns:
            Updated qualification result
        """
        try:
            # Update prospect with new data
            updated_prospect = qualification.prospect.copy(update=new_data)
            
            # Re-qualify with updated information
            new_qualification = await self._qualify_prospect(updated_prospect, None)
            
            if new_qualification:
                # Mark as re-qualified
                new_qualification.requalification_date = datetime.now()
                new_qualification.previous_score = qualification.overall_score
                
            return new_qualification
            
        except Exception as e:
            self.logger.error(f"Error re-qualifying lead: {e}")
            return qualification
    
    def get_qualification_summary(self, state: LinkedInAgencyState) -> Dict:
        """Get a summary of qualification results."""
        qualified_leads = state.qualified_leads
        
        if not qualified_leads:
            return {"message": "No qualified leads found"}
        
        # Calculate statistics
        scores = [lead.overall_score for lead in qualified_leads]
        budget_scores = [lead.budget_score for lead in qualified_leads]
        authority_scores = [lead.authority_score for lead in qualified_leads]
        need_scores = [lead.need_score for lead in qualified_leads]
        timeline_scores = [lead.timeline_score for lead in qualified_leads]
        
        return {
            "total_qualified": len(qualified_leads),
            "average_overall_score": sum(scores) / len(scores),
            "average_budget_score": sum(budget_scores) / len(budget_scores),
            "average_authority_score": sum(authority_scores) / len(authority_scores),
            "average_need_score": sum(need_scores) / len(need_scores),
            "average_timeline_score": sum(timeline_scores) / len(timeline_scores),
            "high_priority_leads": len([lead for lead in qualified_leads if lead.is_high_priority()]),
            "critical_leads": len([lead for lead in qualified_leads if lead.get_priority_level() == "critical"]),
            "top_approaches": self._get_top_approaches(qualified_leads),
            "disqualified_count": len(state.disqualified_prospects)
        }
    
    def _get_top_approaches(self, qualified_leads: List[QualificationResult]) -> Dict[str, int]:
        """Get the most recommended outreach approaches."""
        approaches = {}
        for lead in qualified_leads:
            approach = lead.recommended_approach
            approaches[approach] = approaches.get(approach, 0) + 1
        
        # Sort by frequency
        return dict(sorted(approaches.items(), key=lambda x: x[1], reverse=True)) 