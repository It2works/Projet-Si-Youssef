"""
Main FastAPI Application for Industrial Alarm Analysis API
Provides REST endpoints for alarm analysis using Qwen 2.5 7B model
"""

import time
import asyncio
from datetime import datetime
from typing import Dict, Any, List, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from api.models import (
    AlarmInput, AlarmAnalysis, BatchAnalysisResult, StreamAnalysisResponse,
    HealthResponse, ErrorResponse, AnalysisResponse, AlarmBatchInput
)
from services.alarm_analyzer import get_alarm_analyzer, AlarmAnalyzer
from services.ollama_service import get_ollama_service, OllamaLLMService
from services.knowledge_base import get_knowledge_base, AlarmKnowledgeBase
from utils.config import get_settings, initialize_config
from utils.logger import (
    get_logger, RequestLogger, performance_logger, error_logger, health_logger
)

# Initialize configuration
settings = initialize_config()
logger = get_logger(__name__)

# Global state
model_loaded = False
knowledge_base_loaded = False
startup_time = datetime.now()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting Industrial Alarm Analysis API")
    health_logger.log_startup(settings.dict())

    try:
        # Initialize knowledge base
        logger.info("Loading knowledge base from CSV...")
        kb = get_knowledge_base()
        global knowledge_base_loaded
        knowledge_base_loaded = True
        logger.info(f"Knowledge base loaded: {len(kb.alarms)} alarms")

        # Initialize Ollama service (fast startup!)
        logger.info("Connecting to Ollama service...")
        start_time = time.time()
        ollama_service = get_ollama_service()
        load_time = time.time() - start_time
        global model_loaded
        model_loaded = True

        model_info = ollama_service.get_model_info()
        performance_logger.log_model_loading(load_time, model_info)

        logger.info("API startup completed successfully")

    except Exception as e:
        logger.error(f"Error during startup: {e}")
        error_logger.log_model_error(e, {"context": "startup"})
        raise

    yield

    # Shutdown
    logger.info("Shutting down API...")
    health_logger.log_shutdown()
    # No cleanup needed for Ollama - it manages its own resources
    logger.info("Shutdown completed successfully")

# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-powered industrial alarm analysis API using Qwen 2.5 7B",
    lifespan=lifespan,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=settings.cors_methods,
    allow_headers=settings.cors_headers,
)

# API Dependencies
def get_analyzer() -> AlarmAnalyzer:
    """Get alarm analyzer instance"""
    return get_alarm_analyzer()

def get_llm() -> OllamaLLMService:
    """Get Ollama service instance"""
    return get_ollama_service()

def get_kb() -> AlarmKnowledgeBase:
    """Get knowledge base instance"""
    return get_knowledge_base()

# Request validation helper
async def validate_alarm_input(alarm_input: AlarmInput) -> AlarmInput:
    """Validate and enhance alarm input"""
    # Add any additional validation logic here
    return alarm_input

# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information"""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "operational",
        "endpoints": {
            "docs": "/docs",
            "health": "/api/v1/health",
            "analyze": "/api/v1/analyze",
            "batch": "/api/v1/analyze/batch",
            "stream": "/api/v1/monitor/stream"
        },
        "timestamp": datetime.now().isoformat()
    }

# Health check endpoint
@app.get("/api/v1/health", response_model=HealthResponse, tags=["Health"])
async def health_check(llm: OllamaLLMService = Depends(get_llm), kb: AlarmKnowledgeBase = Depends(get_kb)):
    """Health check endpoint"""
    try:
        uptime = (datetime.now() - startup_time).total_seconds()
        model_info = llm.get_model_info()

        health_status = {
            "status": "healthy" if model_loaded and knowledge_base_loaded else "degraded",
            "model_loaded": model_info.get("model_loaded", False),
            "gpu_available": True,  # Ollama uses GPU if available
            "gpu_memory_used": None,  # Ollama manages memory internally
            "knowledge_base_loaded": knowledge_base_loaded,
            "total_alarms_known": len(kb.alarms),
            "uptime_seconds": uptime,
            "version": settings.app_version
        }

        health_logger.log_health_status(health_status)

        return HealthResponse(**health_status)

    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Service unavailable: {str(e)}"
        )

# Single alarm analysis endpoint
@app.post("/api/v1/analyze", response_model=AlarmAnalysis, tags=["Analysis"])
async def analyze_alarm(
    alarm_input: AlarmInput,
    analyzer: AlarmAnalyzer = Depends(get_analyzer)
):
    """Analyze a single alarm and provide recommendations"""
    request_id = f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
    endpoint = "/api/v1/analyze"
    method = "POST"

    with RequestLogger(request_id, endpoint, method) as log:
        try:
            start_time = time.time()

            # Validate input
            validated_input = await validate_alarm_input(alarm_input)

            # Analyze alarm
            log.info(f"Analyzing alarm: {validated_input.variable_name} bit {validated_input.bit_number}")
            analysis = analyzer.analyze_single_alarm(validated_input)

            processing_time = time.time() - start_time
            log.info(f"Analysis completed in {processing_time:.2f}s")

            performance_logger.log_api_response(endpoint, 200, processing_time)

            return analysis

        except ValidationError as e:
            error_logger.log_validation_error(e, alarm_input.dict())
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Validation error: {str(e)}"
            )
        except Exception as e:
            error_logger.log_api_error(e, {"alarm_input": alarm_input.dict()})
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Analysis error: {str(e)}"
            )

# Batch alarm analysis endpoint
@app.post("/api/v1/analyze/batch", response_model=BatchAnalysisResult, tags=["Analysis"])
async def analyze_batch(
    batch_input: AlarmBatchInput,
    analyzer: AlarmAnalyzer = Depends(get_analyzer)
):
    """Analyze multiple alarms and provide batch recommendations"""
    request_id = f"batch_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
    endpoint = "/api/v1/analyze/batch"
    method = "POST"

    with RequestLogger(request_id, endpoint, method) as log:
        try:
            start_time = time.time()

            # Validate batch size
            if len(batch_input.alarms) > settings.max_alarms_per_batch:
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail=f"Batch size exceeds maximum of {settings.max_alarms_per_batch}"
                )

            log.info(f"Processing batch of {len(batch_input.alarms)} alarms")

            # Analyze batch
            batch_result = analyzer.analyze_batch_alarms(batch_input.alarms)

            processing_time = time.time() - start_time
            log.info(f"Batch analysis completed in {processing_time:.2f}s")

            performance_logger.log_api_response(endpoint, 200, processing_time)

            return BatchAnalysisResult(**batch_result)

        except ValidationError as e:
            error_logger.log_validation_error(e, batch_input.dict())
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Validation error: {str(e)}"
            )
        except Exception as e:
            error_logger.log_api_error(e, {"batch_size": len(batch_input.alarms)})
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Batch analysis error: {str(e)}"
            )

# Stream analysis endpoint (WebSocket-like functionality via POST)
@app.post("/api/v1/monitor/stream", response_model=StreamAnalysisResponse, tags=["Monitoring"])
async def analyze_stream_alarm(
    stream_data: Dict[str, Any],
    analyzer: AlarmAnalyzer = Depends(get_analyzer)
):
    """Analyze alarm from real-time monitoring stream"""
    request_id = f"stream_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"

    try:
        # Extract stream alarm data
        alarm_input = AlarmInput(
            variable_name=stream_data['variable_name'],
            bit_number=stream_data['bit_number'],
            timestamp=datetime.fromisoformat(stream_data['timestamp']),
            value=stream_data.get('value')
        )

        # Analyze stream alarm
        stream_analysis = analyzer.analyze_stream_alarm(stream_data)

        performance_logger.log_api_response("/api/v1/monitor/stream", 200, 0)

        return StreamAnalysisResponse(**stream_analysis)

    except KeyError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Missing required field: {str(e)}"
        )
    except Exception as e:
        error_logger.log_api_error(e, {"stream_data": stream_data})
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Stream analysis error: {str(e)}"
        )

# System information endpoint
@app.get("/api/v1/system/info", tags=["System"])
async def system_info(
    llm: OllamaLLMService = Depends(get_llm),
    kb: AlarmKnowledgeBase = Depends(get_kb)
):
    """Get system information and statistics"""
    try:
        model_info = llm.get_model_info()
        kb_stats = kb.get_alarm_statistics()

        return {
            "application": {
                "name": settings.app_name,
                "version": settings.app_version,
                "environment": settings.environment,
                "uptime_seconds": (datetime.now() - startup_time).total_seconds()
            },
            "model": model_info,
            "knowledge_base": kb_stats,
            "capabilities": {
                "single_analysis": True,
                "batch_analysis": True,
                "stream_monitoring": True,
                "max_batch_size": settings.max_alarms_per_batch,
                "supported_systems": ["GEN", "SST", "TRF", "COM", "SID", "FUM", "RAF", "REL", "ADD"]
            }
        }

    except Exception as e:
        logger.error(f"Error getting system info: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"System info error: {str(e)}"
        )

# Alarm lookup endpoint
@app.get("/api/v1/alarms/{variable_name}/{bit_number}", tags=["Alarms"])
async def get_alarm_info(
    variable_name: str,
    bit_number: int,
    kb: AlarmKnowledgeBase = Depends(get_kb)
):
    """Get information about a specific alarm from the knowledge base"""
    try:
        alarm_info = kb.get_alarm_info(variable_name, bit_number)

        if not alarm_info:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Alarm not found: {variable_name} bit {bit_number}"
            )

        # Format response
        similar_alarms = kb.get_similar_alarms(variable_name)
        location_context = kb.get_location_context(alarm_info.location_code)

        return {
            "alarm_info": {
                "variable_name": alarm_info.variable_name,
                "bit_number": alarm_info.bit_number,
                "alarm_class": alarm_info.alarm_class,
                "alarm_type": alarm_info.alarm_type,
                "description_fr": alarm_info.description_fr,
                "description_en": alarm_info.get_english_description(),
                "location_code": alarm_info.location_code,
                "location_context": location_context,
                "alarm_id": alarm_info.alarm_id
            },
            "similar_alarms": len(similar_alarms),
            "maintenance_context": kb.get_maintenance_context(alarm_info)
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting alarm info: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Alarm lookup error: {str(e)}"
        )

# Error handlers
@app.exception_handler(ValidationError)
async def validation_exception_handler(request, exc: ValidationError):
    """Handle Pydantic validation errors"""
    error_logger.log_validation_error(exc, {"request": str(request)})
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "Validation Error",
            "detail": exc.errors(),
            "timestamp": datetime.now().isoformat()
        }
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc: HTTPException):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "status_code": exc.status_code,
            "timestamp": datetime.now().isoformat()
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc: Exception):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {exc}")
    error_logger.log_api_error(exc, {"request": str(request)})
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal Server Error",
            "detail": str(exc) if settings.debug else "An unexpected error occurred",
            "timestamp": datetime.now().isoformat()
        }
    )

# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Additional startup logic"""
    logger.info("API routes registered successfully")
    logger.info(f"Documentation available at: http://localhost:{settings.port}/docs")

@app.on_event("shutdown")
async def shutdown_event():
    """Additional shutdown logic"""
    logger.info("API shutting down...")

# Run the application
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "api.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload,
        workers=settings.workers,
        log_level=settings.log_level.lower()
    )