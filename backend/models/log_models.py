from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime

class LogMetadata(BaseModel):
    filename: str
    file_size: int
    upload_timestamp: datetime = Field(default_factory=datetime.utcnow)

class LogStats(BaseModel):
    total_entries: int = 0
    error_count: int = 0
    warning_count: int = 0
    info_count: int = 0
    unique_sources: int = 0
    anomaly_count: int = 0

class LogSummary(BaseModel):
    overview: str = ""
    key_findings: List[str] = []
    anomalies: List[str] = []
    recommendations: List[str] = []

class LogInsights(BaseModel):
    errors: List[Any] = []
    warnings: List[Any] = []
    metrics: Dict[str, Any] = {}
    timestamps: List[str] = []
    sources: List[str] = []
    anomalies: List[Any] = []

class LogAnalysis(BaseModel):
    log_id: str
    metadata: LogMetadata
    stats: LogStats
    summary: LogSummary
    insights: LogInsights
    segments: List[Dict[str, Any]] = []

class LogAnalysisResponse(BaseModel):
    log_id: str
    stats: LogStats
    summary: LogSummary
    insights: LogInsights
    segments: List[Dict[str, Any]]
