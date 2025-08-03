"""
FastAPI main application for the LinkedIn AI agency platform.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging

from config.settings import settings
from models.state import LinkedInAgencyState

# Configure logging
logging.basicConfig(level=getattr(logging, settings.log_level))
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    description="LinkedIn AI Agency Platform API",
    version="1.0.0",
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "LinkedIn AI Agency Platform API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": "2024-01-15T10:00:00Z",
        "version": "1.0.0"
    }


@app.post("/api/v1/workflow/start")
async def start_workflow():
    """Start the LinkedIn AI agency workflow."""
    try:
        # TODO: Implement workflow execution
        return {
            "message": "Workflow started successfully",
            "workflow_id": "workflow_123",
            "status": "running"
        }
    except Exception as e:
        logger.error(f"Error starting workflow: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/workflow/{workflow_id}/status")
async def get_workflow_status(workflow_id: str):
    """Get workflow status."""
    try:
        # TODO: Implement workflow status tracking
        return {
            "workflow_id": workflow_id,
            "status": "running",
            "current_stage": "prospect_discovery",
            "progress": 25
        }
    except Exception as e:
        logger.error(f"Error getting workflow status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/prospects")
async def get_prospects():
    """Get discovered prospects."""
    try:
        # TODO: Implement prospect retrieval
        return {
            "prospects": [],
            "total_count": 0
        }
    except Exception as e:
        logger.error(f"Error getting prospects: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/leads")
async def get_qualified_leads():
    """Get qualified leads."""
    try:
        # TODO: Implement lead retrieval
        return {
            "leads": [],
            "total_count": 0
        }
    except Exception as e:
        logger.error(f"Error getting leads: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/proposals")
async def get_proposals():
    """Get generated proposals."""
    try:
        # TODO: Implement proposal retrieval
        return {
            "proposals": [],
            "total_count": 0
        }
    except Exception as e:
        logger.error(f"Error getting proposals: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 