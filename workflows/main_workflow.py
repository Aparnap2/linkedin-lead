"""
Main LangGraph workflow for orchestrating the LinkedIn AI agency system.
"""

import logging
from typing import Dict, Any
from langgraph.graph import StateGraph, END

from models.state import LinkedInAgencyState
from agents.linkedin_intelligence_agent import LinkedInIntelligenceAgent
from agents.qualification_engine import AIQualificationEngine
from agents.proposal_generator import IntelligentProposalGenerator
from agents.conversation_agent import ConversationManagementAgent
from agents.support_agent import CustomerSupportAgent
from config.settings import settings


def create_linkedin_agency_workflow() -> StateGraph:
    """
    Create the main LangGraph workflow for the LinkedIn AI agency system.
    
    Returns:
        Compiled LangGraph workflow
    """
    logger = logging.getLogger(__name__)
    
    # Initialize the workflow
    workflow = StateGraph(LinkedInAgencyState)
    
    # Initialize agents
    linkedin_agent = LinkedInIntelligenceAgent()
    qualification_engine = AIQualificationEngine()
    proposal_generator = IntelligentProposalGenerator()
    conversation_agent = ConversationManagementAgent()
    support_agent = CustomerSupportAgent()
    
    # Define workflow nodes
    workflow.add_node("prospect_discovery", linkedin_agent.discover_prospects)
    workflow.add_node("lead_qualification", qualification_engine.qualify_prospects)
    workflow.add_node("proposal_generation", proposal_generator.generate_proposals)
    workflow.add_node("outreach_automation", conversation_agent.send_outreach)
    workflow.add_node("response_handling", conversation_agent.handle_responses)
    workflow.add_node("support_management", support_agent.provide_support)
    
    # Define conditional routing functions
    def route_after_qualification(state: LinkedInAgencyState) -> str:
        """Route after qualification based on results."""
        if len(state.qualified_leads) > 0:
            logger.info(f"Routing to proposal generation with {len(state.qualified_leads)} qualified leads")
            return "proposal_generation"
        else:
            logger.warning("No qualified leads found, routing back to prospect discovery")
            return "prospect_discovery"
    
    def route_after_proposals(state: LinkedInAgencyState) -> str:
        """Route after proposal generation based on results."""
        if len(state.proposals_generated) > 0:
            logger.info(f"Routing to outreach automation with {len(state.proposals_generated)} proposals")
            return "outreach_automation"
        else:
            logger.warning("No proposals generated, ending workflow")
            return END
    
    def route_after_outreach(state: LinkedInAgencyState) -> str:
        """Route after outreach based on responses."""
        if len(state.responses_received) > 0:
            logger.info(f"Routing to response handling with {len(state.responses_received)} responses")
            return "response_handling"
        else:
            logger.info("No responses received, routing to support management")
            return "support_management"
    
    def route_after_responses(state: LinkedInAgencyState) -> str:
        """Route after response handling."""
        active_conversations = len(state.conversations_active)
        if active_conversations > 0:
            logger.info(f"Routing to support management with {active_conversations} active conversations")
            return "support_management"
        else:
            logger.info("No active conversations, ending workflow")
            return END
    
    # Define conditional edges
    workflow.add_conditional_edges(
        "lead_qualification",
        route_after_qualification,
        {
            "proposal_generation": "proposal_generation",
            "prospect_discovery": "prospect_discovery"
        }
    )
    
    workflow.add_conditional_edges(
        "proposal_generation",
        route_after_proposals,
        {
            "outreach_automation": "outreach_automation",
            END: END
        }
    )
    
    workflow.add_conditional_edges(
        "outreach_automation",
        route_after_outreach,
        {
            "response_handling": "response_handling",
            "support_management": "support_management"
        }
    )
    
    workflow.add_conditional_edges(
        "response_handling",
        route_after_responses,
        {
            "support_management": "support_management",
            END: END
        }
    )
    
    # Define direct edges
    workflow.add_edge("prospect_discovery", "lead_qualification")
    workflow.add_edge("support_management", END)
    
    # Set entry point
    workflow.set_entry_point("prospect_discovery")
    
    # Compile the workflow
    compiled_workflow = workflow.compile()
    
    logger.info("LinkedIn AI agency workflow compiled successfully")
    
    return compiled_workflow


def create_optimized_workflow() -> StateGraph:
    """
    Create an optimized workflow with parallel processing and error handling.
    
    Returns:
        Compiled optimized workflow
    """
    logger = logging.getLogger(__name__)
    
    # Initialize the workflow
    workflow = StateGraph(LinkedInAgencyState)
    
    # Initialize agents with optimized configurations
    linkedin_agent = LinkedInIntelligenceAgent({
        "max_concurrent_searches": 5,
        "rate_limit_delay": 1.0
    })
    
    qualification_engine = AIQualificationEngine()
    proposal_generator = IntelligentProposalGenerator()
    conversation_agent = ConversationManagementAgent()
    support_agent = CustomerSupportAgent()
    
    # Define workflow nodes with error handling
    workflow.add_node("prospect_discovery", _with_error_handling(linkedin_agent.discover_prospects))
    workflow.add_node("lead_qualification", _with_error_handling(qualification_engine.qualify_prospects))
    workflow.add_node("proposal_generation", _with_error_handling(proposal_generator.generate_proposals))
    workflow.add_node("outreach_automation", _with_error_handling(conversation_agent.send_outreach))
    workflow.add_node("response_handling", _with_error_handling(conversation_agent.handle_responses))
    workflow.add_node("support_management", _with_error_handling(support_agent.provide_support))
    
    # Add error handling node
    workflow.add_node("error_handler", _handle_workflow_error)
    
    # Define routing with error handling
    def route_with_error_handling(state: LinkedInAgencyState) -> str:
        """Route with error handling."""
        if state.current_stage == "error":
            return "error_handler"
        
        # Normal routing logic
        if state.current_stage == "qualification":
            return route_after_qualification(state)
        elif state.current_stage == "proposal_generation":
            return route_after_proposals(state)
        elif state.current_stage == "outreach_automation":
            return route_after_outreach(state)
        elif state.current_stage == "response_handling":
            return route_after_responses(state)
        else:
            return "prospect_discovery"
    
    # Define conditional edges with error handling
    workflow.add_conditional_edges(
        "prospect_discovery",
        route_with_error_handling,
        {
            "lead_qualification": "lead_qualification",
            "error_handler": "error_handler",
            END: END
        }
    )
    
    workflow.add_conditional_edges(
        "lead_qualification",
        route_with_error_handling,
        {
            "proposal_generation": "proposal_generation",
            "prospect_discovery": "prospect_discovery",
            "error_handler": "error_handler",
            END: END
        }
    )
    
    workflow.add_conditional_edges(
        "proposal_generation",
        route_with_error_handling,
        {
            "outreach_automation": "outreach_automation",
            "error_handler": "error_handler",
            END: END
        }
    )
    
    workflow.add_conditional_edges(
        "outreach_automation",
        route_with_error_handling,
        {
            "response_handling": "response_handling",
            "support_management": "support_management",
            "error_handler": "error_handler",
            END: END
        }
    )
    
    workflow.add_conditional_edges(
        "response_handling",
        route_with_error_handling,
        {
            "support_management": "support_management",
            "error_handler": "error_handler",
            END: END
        }
    )
    
    workflow.add_conditional_edges(
        "error_handler",
        _route_after_error,
        {
            "prospect_discovery": "prospect_discovery",
            END: END
        }
    )
    
    # Set entry point
    workflow.set_entry_point("prospect_discovery")
    
    # Compile the workflow
    compiled_workflow = workflow.compile()
    
    logger.info("Optimized LinkedIn AI agency workflow compiled successfully")
    
    return compiled_workflow


def _with_error_handling(func):
    """Decorator to add error handling to workflow functions."""
    async def wrapper(state: LinkedInAgencyState) -> LinkedInAgencyState:
        try:
            return await func(state)
        except Exception as e:
            state.add_error(f"Error in {func.__name__}: {str(e)}")
            state.update_stage("error")
            return state
    return wrapper


async def _handle_workflow_error(state: LinkedInAgencyState) -> LinkedInAgencyState:
    """Handle workflow errors and attempt recovery."""
    logger = logging.getLogger(__name__)
    
    logger.error(f"Workflow error occurred: {state.error_log[-1] if state.error_log else 'Unknown error'}")
    
    # Attempt to recover based on error type
    if "rate limit" in str(state.error_log[-1]).lower():
        # Wait and retry
        import asyncio
        await asyncio.sleep(60)  # Wait 1 minute
        state.update_stage("prospect_discovery")
    elif "api" in str(state.error_log[-1]).lower():
        # API error, try alternative approach
        state.update_stage("prospect_discovery")
    else:
        # Unknown error, end workflow
        state.update_stage("error")
    
    return state


def _route_after_error(state: LinkedInAgencyState) -> str:
    """Route after error handling."""
    if state.current_stage == "error":
        return END
    else:
        return "prospect_discovery"


def route_after_qualification(state: LinkedInAgencyState) -> str:
    """Route after qualification based on results."""
    if len(state.qualified_leads) > 0:
        return "proposal_generation"
    else:
        return "prospect_discovery"


def route_after_proposals(state: LinkedInAgencyState) -> str:
    """Route after proposal generation based on results."""
    if len(state.proposals_generated) > 0:
        return "outreach_automation"
    else:
        return END


def route_after_outreach(state: LinkedInAgencyState) -> str:
    """Route after outreach based on responses."""
    if len(state.responses_received) > 0:
        return "response_handling"
    else:
        return "support_management"


def route_after_responses(state: LinkedInAgencyState) -> str:
    """Route after response handling."""
    active_conversations = len(state.conversations_active)
    if active_conversations > 0:
        return "support_management"
    else:
        return END 