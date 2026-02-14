# Installation Guide

## Prerequisites

- Python 3.11 or higher
- Node.js 18 or higher
- PostgreSQL 15 or higher
- Docker & Docker Compose (optional)
- Azure OpenAI API access

## Quick Start with Docker

The easiest way to get started is using Docker Compose:

```bash
# 1. Clone the repository
git clone https://github.com/your-username/docuchat-pro.git
cd docuchat-pro

# 2. Configure environment variables
cp .env.example .env
# Edit .env with your Azure OpenAI credentials

# 3. Start all services
docker-compose up -d

# 4. Access the application
# Frontend: http://localhost:3000
# API Docs: http://localhost:8000/docs
```

## Manual Installation

### Backend Setup

```bash
# 1. Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env file with your configuration

# 4. Setup database
# Make sure PostgreSQL is running
# The database will be created automatically on first run

# 5. Run the backend
uvicorn src.api.main:app --reload
```

The API will be available at `http://localhost:8000`

### Frontend Setup

```bash
# 1. Navigate to frontend directory
cd frontend

# 2. Install dependencies
npm install

# 3. Start development server
npm start
```

The frontend will be available at `http://localhost:3000`

## Environment Variables

### Required Variables

```bash
# Azure OpenAI
AZURE_OPENAI_API_KEY=your-api-key
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=text-embedding-ada-002
AZURE_OPENAI_API_VERSION=2024-02-15-preview

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/docuchat_db
```

### Optional Variables

```bash
# File Upload
MAX_FILE_SIZE_MB=10
ALLOWED_EXTENSIONS=pdf,docx,txt

# RAG Configuration
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
MAX_CHUNKS_RETRIEVED=5

# Logging
LOG_LEVEL=INFO
```

## Database Migration

If you need to reset the database:

```bash
# Drop all tables and recreate
python -c "from src.database.database import init_db; import asyncio; asyncio.run(init_db())"
```

## Troubleshooting

### Port Already in Use

If port 8000 or 3000 is already in use:

```bash
# Change backend port
uvicorn src.api.main:app --port 8080

# Change frontend port
PORT=3001 npm start
```

### Database Connection Error

Make sure PostgreSQL is running and the connection string is correct:

```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Start PostgreSQL
sudo systemctl start postgresql
```

### Azure OpenAI Connection Error

Verify your Azure OpenAI credentials:

```bash
# Test connection
python -c "from openai import AzureOpenAI; client = AzureOpenAI(api_key='your-key', azure_endpoint='your-endpoint'); print('Connection successful!')"
```

## Production Deployment

### Using Docker

```bash
# Build and run in production mode
docker-compose -f docker-compose.prod.yml up -d
```

### Manual Deployment

1. Set `DEBUG=False` in .env
2. Use a production WSGI server:

```bash
pip install gunicorn
gunicorn src.api.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

3. Build frontend for production:

```bash
cd frontend
npm run build
# Serve the build folder with nginx or similar
```

## Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_rag_agent.py -v
```

## Next Steps

- Read the [API Documentation](http://localhost:8000/docs)
- Check out [Usage Examples](./USAGE.md)
- Learn about [Architecture](./ARCHITECTURE.md)
