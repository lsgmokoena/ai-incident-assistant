from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from database import engine, Base, get_db
import models
from routers import logs
from core.logging import setup_logging, get_logger

# Setup logging
setup_logging(log_level="INFO")
logger = get_logger(__name__)

# Create FastAPI application
app = FastAPI(
    title="AI Incident Assistant API",
    description="Enterprise-grade incident management system with AI capabilities",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Include routers
app.include_router(logs.router)

# Create database tables - will fail if database is not available
logger.info("Initializing database tables...")
Base.metadata.create_all(bind=engine)
logger.info("✓ Database connected and tables created successfully")

@app.get("/health", tags=["health"])
def health_check():
    """Health check endpoint to verify API is running"""
    logger.debug("Health check requested")
    return {"status": "ok"}

@app.get("/db-test", tags=["health"])
def test_database_connection(db: Session = Depends(get_db)):
    """Test database connection and display table info"""
    logger.info("Database connection test requested")
    
    try:
        # Try a simple query
        db.execute("SELECT 1")
        
        # Get table names
        from sqlalchemy import inspect
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        
        logger.info(f"Database test successful - found {len(tables)} tables")
        
        return {
            "status": "connected",
            "database": "incident_db",
            "tables": tables,
            "message": "Database connection successful"
        }
    except Exception as e:
        logger.error(f"Database test failed: {str(e)}")
        return {
            "status": "error",
            "message": str(e)
        }
