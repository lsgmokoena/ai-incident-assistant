"""
Logs Router
-----------
API endpoints for log management.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from typing import Optional

from database import get_db
from schemas.log import LogCreate, LogResponse, LogListResponse
from crud import log as log_crud
from core.logging import get_logger

# Create router
router = APIRouter(
    prefix="/logs",
    tags=["logs"],
    responses={404: {"description": "Not found"}},
)

# Get logger
logger = get_logger(__name__)


@router.post(
    "/",
    response_model=LogResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new log entry",
    description="Create a new log entry associated with an incident"
)
async def create_log(
    log_data: LogCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new log entry.
    
    - **incident_id**: ID of the incident this log belongs to
    - **message**: Log message content (1-1000 characters)
    - **log_level**: Log level (INFO, WARNING, ERROR, DEBUG)
    - **created_by**: Optional user identifier who created the log
    
    Returns the created log with ID and timestamp.
    """
    try:
        logger.info(
            f"Creating log for incident {log_data.incident_id}: "
            f"{log_data.log_level} - {log_data.message[:50]}..."
        )
        
        # Create log in database
        db_log = log_crud.create_log(db, log_data)
        
        logger.info(f"Successfully created log with ID: {db_log.id}")
        
        return db_log
        
    except SQLAlchemyError as e:
        logger.error(f"Database error creating log: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create log entry"
        )
    except Exception as e:
        logger.error(f"Unexpected error creating log: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred"
        )


@router.get(
    "/{log_id}",
    response_model=LogResponse,
    summary="Get log by ID",
    description="Retrieve a specific log entry by its ID"
)
async def get_log(
    log_id: int,
    db: Session = Depends(get_db)
):
    """
    Retrieve a log entry by its ID.
    
    - **log_id**: Unique identifier of the log
    """
    logger.info(f"Fetching log with ID: {log_id}")
    
    db_log = log_crud.get_log_by_id(db, log_id)
    
    if not db_log:
        logger.warning(f"Log not found: {log_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Log with ID {log_id} not found"
        )
    
    return db_log


@router.get(
    "/",
    response_model=LogListResponse,
    summary="List all logs",
    description="Retrieve all logs with optional pagination and filtering"
)
async def list_logs(
    incident_id: Optional[int] = Query(None, description="Filter by incident ID"),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    db: Session = Depends(get_db)
):
    """
    List logs with optional filtering and pagination.
    
    - **incident_id**: Optional filter by incident ID
    - **skip**: Number of records to skip (for pagination)
    - **limit**: Maximum number of records to return (1-1000)
    """
    logger.info(
        f"Listing logs - incident_id: {incident_id}, skip: {skip}, limit: {limit}"
    )
    
    try:
        if incident_id is not None:
            logs = log_crud.get_logs_by_incident(db, incident_id, skip, limit)
            total = log_crud.count_logs(db, incident_id)
        else:
            logs = log_crud.get_all_logs(db, skip, limit)
            total = log_crud.count_logs(db)
        
        logger.info(f"Retrieved {len(logs)} logs (total: {total})")
        
        return LogListResponse(total=total, logs=logs)
        
    except SQLAlchemyError as e:
        logger.error(f"Database error listing logs: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve logs"
        )


@router.delete(
    "/{log_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a log",
    description="Delete a log entry by its ID"
)
async def delete_log(
    log_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete a log entry.
    
    - **log_id**: Unique identifier of the log to delete
    """
    logger.info(f"Attempting to delete log with ID: {log_id}")
    
    try:
        deleted = log_crud.delete_log(db, log_id)
        
        if not deleted:
            logger.warning(f"Log not found for deletion: {log_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Log with ID {log_id} not found"
            )
        
        logger.info(f"Successfully deleted log with ID: {log_id}")
        
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        logger.error(f"Database error deleting log: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete log"
        )
