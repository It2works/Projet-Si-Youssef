"""
Pydantic models for API request and response validation
Defines data structures for alarm analysis API
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class AlarmSeverity(str, Enum):
    """Severity levels for alarms"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class RecommendationType(str, Enum):
    """Types of recommendations"""
    MAINTENANCE = "maintenance"
    SAFETY = "safety"
    OPERATIONAL = "operational"

class PriorityLevel(str, Enum):
    """Priority levels for actions"""
    IMMEDIATE = "immediate"
    URGENT = "urgent"
    NORMAL = "normal"
    LOW = "low"

class AlarmInput(BaseModel):
    """Input model for single alarm analysis"""
    variable_name: str = Field(..., description="Alarm variable name (e.g., FP_ALM_GEN_DB222_DD0)")
    bit_number: int = Field(..., description="Bit number of the alarm", ge=0, le=31)
    timestamp: Optional[datetime] = Field(default_factory=datetime.now, description="Alarm timestamp")
    additional_context: Optional[str] = Field(default="", description="Additional context or observations")
    value: Optional[str] = Field(default=None, description="Current value or state of the variable")
    operator_notes: Optional[str] = Field(default=None, description="Notes from system operator")

    @validator('variable_name')
    def validate_variable_name(cls, v):
        """Validate variable name format"""
        if not v.startswith('FP_ALM_'):
            raise ValueError('Variable name must start with FP_ALM_')
        return v

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class AlarmBatchInput(BaseModel):
    """Input model for batch alarm analysis"""
    alarms: List[AlarmInput] = Field(..., description="List of alarms to analyze", min_items=1, max_items=50)
    batch_id: Optional[str] = Field(default=None, description="Optional batch identifier")
    analysis_mode: Optional[str] = Field(default="correlated", description="Analysis mode: correlated, sequential, or independent")
    timeout_seconds: Optional[int] = Field(default=300, description="Maximum time for batch analysis", ge=10, le=600)

    @validator('analysis_mode')
    def validate_analysis_mode(cls, v):
        """Validate analysis mode"""
        allowed_modes = ['correlated', 'sequential', 'independent']
        if v not in allowed_modes:
            raise ValueError(f'Analysis mode must be one of {allowed_modes}')
        return v

class StreamAlarmInput(BaseModel):
    """Input model for real-time alarm stream"""
    variable_name: str
    bit_number: int
    timestamp: datetime
    value: Optional[str] = None
    sequence_number: Optional[int] = None
    stream_id: Optional[str] = None

class StreamSubscription(BaseModel):
    """Model for stream subscription"""
    stream_id: str
    filter_criteria: Optional[Dict[str, Any]] = None
    max_alarms: Optional[int] = Field(default=100, ge=1, le=1000)
    time_window: Optional[int] = Field(default=3600, description="Time window in seconds", ge=60, le=86400)

class Recommendation(BaseModel):
    """Individual recommendation"""
    type: RecommendationType
    title: str
    description: str
    priority: PriorityLevel
    estimated_duration: Optional[str] = None
    required_skills: Optional[List[str]] = None
    resources_needed: Optional[List[str]] = None

class SafetyProcedure(BaseModel):
    """Safety procedure or precaution"""
    procedure_type: str
    description: str
    required: bool
    ppe_required: Optional[List[str]] = None
    training_level: Optional[str] = None

class MaintenanceAction(BaseModel):
    """Specific maintenance action"""
    action: str
    priority: PriorityLevel
    estimated_time: Optional[str] = None
    required_parts: Optional[List[str]] = None
    required_tools: Optional[List[str]] = None
    skill_level: Optional[str] = None
    safety_precautions: Optional[List[str]] = None

class OperationalAdjustment(BaseModel):
    """Operational recommendation"""
    adjustment: str
    rationale: str
    expected_outcome: str
    potential_risks: Optional[List[str]] = None
    monitoring_requirements: Optional[List[str]] = None

class AlarmAnalysis(BaseModel):
    """Complete alarm analysis result"""
    alarm_id: str
    severity: AlarmSeverity
    system: str
    location: str
    description: str
    technical_details: Dict[str, Any]
    recommendations: List[Recommendation]
    safety_procedures: List[SafetyProcedure]
    maintenance_actions: List[MaintenanceAction]
    operational_adjustments: List[OperationalAdjustment]
    timestamp: datetime
    processing_time_ms: int

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class BatchAnalysisResult(BaseModel):
    """Result of batch alarm analysis"""
    batch_id: str
    total_alarms: int
    system_status: str
    overall_severity: AlarmSeverity
    prioritized_actions: List[Dict[str, Any]]
    correlations: List[Dict[str, Any]]
    individual_analyses: List[AlarmAnalysis]
    recommendations_summary: str
    timestamp: datetime
    processing_time_ms: int

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class StreamAnalysisResponse(BaseModel):
    """Response for stream analysis"""
    stream_id: str
    sequence_number: int
    alarm_analysis: AlarmAnalysis
    trend_analysis: Optional[str] = None
    predictive_assessment: Optional[str] = None
    requires_immediate_attention: bool
    timestamp: datetime

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    model_loaded: bool
    gpu_available: bool
    gpu_memory_used: Optional[float] = None
    knowledge_base_loaded: bool
    total_alarms_known: int
    uptime_seconds: float
    version: str

class ErrorResponse(BaseModel):
    """Error response model"""
    error: str
    detail: str
    error_code: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class AnalysisResponse(BaseModel):
    """Standard analysis response wrapper"""
    success: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    warning: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.now)

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

# Utility functions for model conversion
def alarm_input_to_dict(alarm: AlarmInput) -> Dict[str, Any]:
    """Convert AlarmInput to dictionary"""
    return {
        "variable_name": alarm.variable_name,
        "bit_number": alarm.bit_number,
        "timestamp": alarm.timestamp.isoformat() if alarm.timestamp else None,
        "additional_context": alarm.additional_context,
        "value": alarm.value,
        "operator_notes": alarm.operator_notes
    }

def create_error_response(error_msg: str, detail: str = "", error_code: str = None) -> ErrorResponse:
    """Create standardized error response"""
    return ErrorResponse(
        error=error_msg,
        detail=detail,
        error_code=error_code,
        timestamp=datetime.now()
    )

def create_success_response(data: Dict[str, Any], metadata: Dict[str, Any] = None) -> AnalysisResponse:
    """Create standardized success response"""
    return AnalysisResponse(
        success=True,
        data=data,
        metadata=metadata or {}
    )