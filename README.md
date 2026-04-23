# AI Incident Assistant API

Enterprise-grade incident management system with AI capabilities.

## 🏗️ Architecture

```
ai-incident-assistant/
├── main.py                 # FastAPI application entry point
├── database.py             # Database configuration and session management
├── models.py               # SQLAlchemy ORM models
├── .env                    # Environment variables
├── routers/                # API route handlers
│   ├── __init__.py
│   └── logs.py             # Log management endpoints
├── schemas/                # Pydantic models for validation
│   ├── __init__.py
│   └── log.py              # Log request/response schemas
├── crud/                   # Database operations
│   ├── __init__.py
│   └── log.py              # Log CRUD operations
└── core/                   # Core functionality
    ├── __init__.py
    └── logging.py          # Logging configuration
```

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Docker (for PostgreSQL)
- Virtual environment activated

### Start the Server

```powershell
# Make sure Docker PostgreSQL is running
docker ps | Select-String postgres-incident

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Start the API server
uvicorn main:app --reload
```

Server will be available at: **http://127.0.0.1:8000**

## 📚 API Documentation

### Interactive Documentation
- **Swagger UI**: http://127.0.0.1:8000/docs
- **ReDoc**: http://127.0.0.1:8000/redoc

### Health Endpoints

#### Health Check
```http
GET /health
```

#### Database Connection Test
```http
GET /db-test
```

### Log Management Endpoints

#### Create Log Entry
```http
POST /logs/
Content-Type: application/json

{
  "incident_id": 1,
  "message": "User reported slow performance in checkout",
  "log_level": "INFO",
  "created_by": "john.doe@company.com"
}
```

**Response** (201 Created):
```json
{
  "id": 1,
  "incident_id": 1,
  "message": "User reported slow performance in checkout",
  "log_level": "INFO",
  "created_by": "john.doe@company.com",
  "created_at": "2026-04-23T10:30:00"
}
```

#### Get Log by ID
```http
GET /logs/{log_id}
```

#### List All Logs
```http
GET /logs/?skip=0&limit=100&incident_id=1
```

Query Parameters:
- `incident_id` (optional): Filter by incident ID
- `skip` (default: 0): Number of records to skip
- `limit` (default: 100, max: 1000): Records per page

**Response** (200 OK):
```json
{
  "total": 5,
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
```

#### Delete Log
```http
DELETE /logs/{log_id}
```

**Response** (204 No Content)

## 🗄️ Database Schema

### Logs Table
```sql
CREATE TABLE logs (
    id SERIAL PRIMARY KEY,
    incident_id INTEGER NOT NULL,
    message VARCHAR(1000) NOT NULL,
    log_level VARCHAR(20) NOT NULL,
    created_by VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (incident_id) REFERENCES incidents(id)
);
```

## 🧪 Testing with cURL

### Create a Log
```bash
curl -X POST "http://127.0.0.1:8000/logs/" \
  -H "Content-Type: application/json" \
  -d '{
    "incident_id": 1,
    "message": "System performance degraded",
    "log_level": "WARNING",
    "created_by": "admin@company.com"
  }'
```

### List Logs
```bash
curl "http://127.0.0.1:8000/logs/?limit=10"
```

## 🔧 Development

### Code Organization

- **Routers**: Define API endpoints and handle HTTP requests
- **Schemas**: Validate request/response data using Pydantic
- **CRUD**: Perform database operations (Create, Read, Update, Delete)
- **Core**: Shared utilities like logging, configuration

### Adding New Endpoints

1. Create schema in `schemas/`
2. Create CRUD operations in `crud/`
3. Create router in `routers/`
4. Include router in `main.py`

### Logging

All operations are automatically logged:
```python
from core.logging import get_logger

logger = get_logger(__name__)
logger.info("Operation completed")
logger.error("Operation failed")
```

## 🐳 Docker PostgreSQL

### Start Container
```powershell
docker run --name postgres-incident \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=incident_db \
  -p 5432:5432 \
  -d postgres:17
```

### Stop Container
```powershell
docker stop postgres-incident
```

### View Logs
```powershell
docker logs postgres-incident
```

## 🛠️ Environment Variables

Create a `.env` file in the root directory:

```env
DATABASE_URL=postgresql://postgres:postgres@127.0.0.1:5432/incident_db
```

## 📊 Monitoring

Application logs include:
- Request/response details
- Database operations
- Error tracking
- Performance metrics

View logs in the console where uvicorn is running.

## 🔐 Security Considerations

- Validate all inputs using Pydantic schemas
- Use parameterized queries (SQLAlchemy ORM)
- Environment variables for sensitive data
- CORS configuration (to be added)
- Authentication/Authorization (to be added)

## 📈 Scalability Features

- **Pagination**: All list endpoints support skip/limit
- **Database Connection Pooling**: Handled by SQLAlchemy
- **Async Support**: FastAPI async capabilities
- **Modular Architecture**: Easy to extend with new features

## 🚧 Roadmap

- [ ] Incident CRUD endpoints
- [ ] User authentication
- [ ] AI-powered incident analysis
- [ ] Real-time notifications
- [ ] Advanced search and filtering
- [ ] Metrics and analytics dashboard
- [ ] File attachment support

## 📝 License

Proprietary - AI SDLC Automator
