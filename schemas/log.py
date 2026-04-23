"""
Log Schemas
-----------
Pydantic models for log request/response validation and serialization.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class LogBase(BaseModel):
    """Base schema for log with common attributes"""
    message: str = Field(..., min_length=1, max_length=1000, description="Log message content")
    log_level: str = Field(..., description="Log level (INFO, WARNING, ERROR, DEBUG)")
    created_by: Optional[str] = Field(None, max_length=100, description="User who created the log")


class LogCreate(LogBase):
    """Schema for creating a new log entry"""
    incident_id: int = Field(..., gt=0, description="ID of the associated incident")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "incident_id": 1,
                "message": "User reported slow performance in the checkout process",
                "log_level": "INFO",
                "created_by": "john.doe@company.com"
            }
        }
    )


class LogResponse(LogBase):
    """Schema for log response"""
    id: int = Field(..., description="Unique log identifier")
    incident_id: int = Field(..., description="Associated incident ID")
    created_at: datetime = Field(..., description="Timestamp when log was created")

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "incident_id": 1,
                "message": "User reported slow performance in the checkout process",
                "log_level": "INFO",
                "created_by": "john.doe@company.com",
                "created_at": "2026-04-23T10:30:00"
            }
        }
    )


class LogListResponse(BaseModel):
    """Schema for paginated list of logs"""
    total: int = Field(..., description="Total number of logs")
    logs: list[LogResponse] = Field(..., description="List of logs")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "total": 2,
                "logs": [
                    {
                        "id": 1,
                        "incident_id": 1,
                        "message": "User reported slow performance",
                        "log_level": "INFO",
                        "created_by": "john.doe@company.com",
                        "created_at": "2026-04-23T10:30:00"
                    }
                ]
            }
        }
    )
