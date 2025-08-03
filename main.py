"""
Main entry point for the LinkedIn AI Agency Platform.
"""

import asyncio
import logging
import sys
from datetime import datetime
from typing import Optional

from workflows.main_workflow import create_linkedin_agency_workflow
from models.state import LinkedInAgencyState
from config.settings import settings


# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/linkedflow.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


async def main():
    """
    Main execution loop for LinkedIn AI Agency System.
    """
    try:
        logger.info("Starting LinkedIn AI Agency Platform...")
        
        # Validate settings
        errors = settings.validate_settings()
        if errors:
            logger.error("Configuration errors found:")
            for error in errors:
                logger.error(f"  - {error}")
            sys.exit(1)
        
        # Create workflow
        workflow = create_linkedin_agency_workflow()
        
        # Initialize state with default search criteria
        initial_state = LinkedInAgencyState(
            search_criteria=settings.get_search_criteria(),
            session_id=f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            config={
                "max_prospects_per_day": settings.max_prospects_per_day,
                "qualification_threshold": settings.qualification_threshold,
                "proposal_generation_limit": settings.proposal_generation_limit
            }
        )
        
        logger.info("Initializing workflow with search criteria:")
        logger.info(f"  Industry keywords: {initial_state.search_criteria.get('industry_keywords')}")
        logger.info(f"  Locations: {initial_state.search_criteria.get('locations')}")
        logger.info(f"  Company sizes: {initial_state.search_criteria.get('company_sizes')}")
        
        # Run the complete workflow
        logger.info("Starting workflow execution...")
        final_state = await workflow.ainvoke(initial_state)
        
        # Log results
        logger.info("Workflow completed successfully!")
        logger.info(f"  Total prospects found: {final_state.get_prospects_count()}")
        logger.info(f"  Qualified leads: {final_state.get_qualified_leads_count()}")
        logger.info(f"  Proposals generated: {final_state.get_proposals_count()}")
        logger.info(f"  Outreach sent: {len(final_state.outreach_sent)}")
        logger.info(f"  Responses received: {len(final_state.responses_received)}")
        logger.info(f"  Workflow duration: {final_state.get_workflow_duration():.2f} seconds")
        
        # Log performance summary
        performance = final_state.get_performance_summary()
        logger.info("Performance Summary:")
        for key, value in performance.items():
            logger.info(f"  {key}: {value}")
        
        # Log any errors or warnings
        if final_state.error_log:
            logger.warning(f"Workflow completed with {len(final_state.error_log)} errors:")
            for error in final_state.error_log[-5:]:  # Show last 5 errors
                logger.warning(f"  - {error}")
        
        if final_state.warnings:
            logger.info(f"Workflow completed with {len(final_state.warnings)} warnings:")
            for warning in final_state.warnings[-5:]:  # Show last 5 warnings
                logger.info(f"  - {warning}")
        
        return final_state
        
    except KeyboardInterrupt:
        logger.info("Workflow interrupted by user")
        return None
        
    except Exception as e:
        logger.error(f"Critical error in main execution: {e}")
        raise


async def run_single_stage(stage: str, state: Optional[LinkedInAgencyState] = None):
    """
    Run a single stage of the workflow for testing.
    
    Args:
        stage: The stage to run
        state: Optional initial state
    """
    try:
        logger.info(f"Running single stage: {stage}")
        
        if state is None:
            state = LinkedInAgencyState(
                search_criteria=settings.get_search_criteria(),
                session_id=f"test_session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            )
        
        workflow = create_linkedin_agency_workflow()
        
        # Run specific stage
        if stage == "prospect_discovery":
            from agents.linkedin_intelligence_agent import LinkedInIntelligenceAgent
            agent = LinkedInIntelligenceAgent()
            result_state = await agent.discover_prospects(state)
        elif stage == "qualification":
            from agents.qualification_engine import AIQualificationEngine
            engine = AIQualificationEngine()
            result_state = await engine.qualify_prospects(state)
        elif stage == "proposal_generation":
            from agents.proposal_generator import IntelligentProposalGenerator
            generator = IntelligentProposalGenerator()
            result_state = await generator.generate_proposals(state)
        else:
            logger.error(f"Unknown stage: {stage}")
            return None
        
        logger.info(f"Stage {stage} completed successfully")
        return result_state
        
    except Exception as e:
        logger.error(f"Error running stage {stage}: {e}")
        return None


def run_api_server():
    """Run the FastAPI server."""
    import uvicorn
    from api.main import app
    
    logger.info("Starting FastAPI server...")
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="LinkedIn AI Agency Platform")
    parser.add_argument(
        "--mode",
        choices=["workflow", "api", "stage"],
        default="workflow",
        help="Run mode: workflow (full workflow), api (FastAPI server), stage (single stage)"
    )
    parser.add_argument(
        "--stage",
        choices=["prospect_discovery", "qualification", "proposal_generation"],
        help="Stage to run when using --mode stage"
    )
    
    args = parser.parse_args()
    
    if args.mode == "workflow":
        asyncio.run(main())
    elif args.mode == "api":
        run_api_server()
    elif args.mode == "stage":
        if not args.stage:
            logger.error("--stage is required when using --mode stage")
            sys.exit(1)
        asyncio.run(run_single_stage(args.stage))
    else:
        logger.error(f"Unknown mode: {args.mode}")
        sys.exit(1) 