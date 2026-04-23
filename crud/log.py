"""
Log CRUD Operations
-------------------
Database operations for log management.
"""

from sqlalchemy.orm import Session
from sqlalchemy import select, func
from typing import Optional
from models import Log
from schemas.log import LogCreate


def create_log(db: Session, log_data: LogCreate) -> Log:
    """
    Create a new log entry in the database.
    
    Args:
        db: Database session
        log_data: Log creation data
        
    Returns:
        Created log object
        
    Raises:
        SQLAlchemyError: If database operation fails
    """
    db_log = Log(
        incident_id=log_data.incident_id,
        message=log_data.message,
        log_level=log_data.log_level,
        created_by=log_data.created_by
    )
    
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    
    return db_log


def get_log_by_id(db: Session, log_id: int) -> Optional[Log]:
    """
    Retrieve a log by its ID.
    
    Args:
        db: Database session
        log_id: Log identifier
        
    Returns:
        Log object if found, None otherwise
    """
    return db.scalar(select(Log).where(Log.id == log_id))


def get_logs_by_incident(
    db: Session, 
    incident_id: int, 
    skip: int = 0, 
    limit: int = 100
) -> list[Log]:
    """
    Retrieve all logs for a specific incident with pagination.
    
    Args:
        db: Database session
        incident_id: Incident identifier
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        List of log objects
    """
    return db.scalars(
        select(Log)
        .where(Log.incident_id == incident_id)
        .order_by(Log.created_at.desc())
        .offset(skip)
        .limit(limit)
    ).all()


def get_all_logs(db: Session, skip: int = 0, limit: int = 100) -> list[Log]:
    """
    Retrieve all logs with pagination.
    
    Args:
        db: Database session
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        List of log objects
    """
    return db.scalars(
        select(Log)
        .order_by(Log.created_at.desc())
        .offset(skip)
        .limit(limit)
    ).all()


def count_logs(db: Session, incident_id: Optional[int] = None) -> int:
    """
    Count total number of logs, optionally filtered by incident.
    
    Args:
        db: Database session
        incident_id: Optional incident identifier for filtering
        
    Returns:
        Total count of logs
    """
    query = select(func.count(Log.id))
    
    if incident_id is not None:
        query = query.where(Log.incident_id == incident_id)
    
    return db.scalar(query) or 0


def delete_log(db: Session, log_id: int) -> bool:
    """
    Delete a log entry by its ID.
    
    Args:
        db: Database session
        log_id: Log identifier
        
    Returns:
        True if deleted, False if not found
    """
    log = get_log_by_id(db, log_id)
    
    if log:
        db.delete(log)
        db.commit()
        return True
    
    return False
