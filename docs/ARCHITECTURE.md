# Architecture Documentation

## System Overview

DocuChat Pro is a production-ready RAG (Retrieval-Augmented Generation) system that combines multiple technologies to provide intelligent document analysis and question answering.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend Layer                        │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         React 18 + Tailwind CSS                       │  │
│  │  - Document Upload UI                                 │  │
│  │  - Chat Interface                                     │  │
│  │  - Document Management                                │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                           │
                           │ REST API
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                      Backend Layer (FastAPI)                 │
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   Document   │  │    Chat      │  │    Health    │     │
│  │   Routes     │  │   Routes     │  │    Routes    │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│         │                 │                   │             │
│         └─────────────────┼───────────────────┘             │
│                           ▼                                 │
│         ┌─────────────────────────────────┐                │
│         │    Request Processing Layer     │                │
│         │  - Validation (Pydantic)        │                │
│         │  - Error Handling               │                │
│         │  - Background Tasks             │                │
│         └─────────────────────────────────┘                │
└─────────────────────────────────────────────────────────────┘
                           │
         ┌─────────────────┼─────────────────┐
         │                 │                 │
         ▼                 ▼                 ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   LangGraph  │  │  Vector DB   │  │  PostgreSQL  │
│    Agents    │  │  (ChromaDB)  │  │   Database   │
│              │  │              │  │              │
│ ┌──────────┐ │  │ ┌──────────┐ │  │ ┌──────────┐ │
│ │RAG Agent │ │  │ │Embeddings│ │  │ │Documents │ │
│ │          │ │  │ │          │ │  │ │Chunks    │ │
│ │ ┌──────┐ │ │  │ │  Azure   │ │  │ │Messages  │ │
│ │ │Query │ │ │  │ │  OpenAI  │ │  │ │Convs     │ │
│ │ │      │ │ │  │ │text-emb  │ │  │ └──────────┘ │
│ │ │Analyze│ │  │ │ada-002   │ │  │              │
│ │ │      │ │ │  │ └──────────┘ │  └──────────────┘
│ │ │Answer│ │ │  │              │
│ │ └──────┘ │ │  │ ┌──────────┐ │
│ └──────────┘ │  │ │Similarity│ │
│              │  │ │  Search  │ │
│   Azure      │  │ │          │ │
│   OpenAI     │  │ │  Cosine  │ │
│   GPT-4      │  │ │Distance  │ │
└──────────────┘  │ └──────────┘ │
                  └──────────────┘
```

## Component Details

### 1. Frontend (React)

**Technology Stack:**
- React 18 for UI
- React Router for navigation
- React Query for data fetching
- Tailwind CSS for styling
- Axios for HTTP requests

**Key Features:**
- Document upload with drag-and-drop
- Real-time chat interface
- Document management dashboard
- Source citation display

### 2. Backend (FastAPI)

**Technology Stack:**
- FastAPI for REST API
- Pydantic for data validation
- SQLAlchemy for ORM
- Alembic for migrations
- Uvicorn as ASGI server

**Key Components:**

#### 2.1 API Routes
- `/api/v1/documents` - Document management
- `/api/v1/chat` - Chat with RAG
- `/api/v1/health` - Health checks

#### 2.2 Request Processing
- Input validation with Pydantic schemas
- Background task processing
- Error handling and logging
- CORS middleware

### 3. LangChain/LangGraph Layer

**Architecture:**

```python
RAGAgent (LangGraph)
│
├─ Node: retrieve_context
│  └─ ChromaDB similarity search
│
├─ Node: analyze_question
│  └─ Azure OpenAI (intent analysis)
│
└─ Node: generate_answer
   └─ Azure OpenAI (GPT-4)
```

**Key Features:**
- State management with TypedDict
- Multi-step reasoning
- Source tracking
- Conversation context

### 4. Vector Store (ChromaDB)

**Features:**
- Cosine similarity search
- Metadata filtering
- Persistent storage
- Efficient indexing

**Data Flow:**
```
Document → Chunks → Embeddings → ChromaDB
                    (Azure OpenAI)
```

### 5. Database (PostgreSQL)

**Schema:**

```sql
documents
├─ id (PK)
├─ filename
├─ file_path
├─ status
└─ timestamps

document_chunks
├─ id (PK)
├─ document_id (FK)
├─ content
├─ vector_id
└─ page_number

conversations
├─ id (PK)
├─ title
└─ timestamps

messages
├─ id (PK)
├─ conversation_id (FK)
├─ role
├─ content
└─ tokens_used

message_sources
├─ message_id (FK)
├─ chunk_id (FK)
└─ relevance_score
```

## Data Flow

### 1. Document Upload Flow

```
User uploads document
    │
    ▼
FastAPI receives file
    │
    ├─ Validate file type/size
    ├─ Save to disk
    └─ Create DB record
    │
    ▼
Background task starts
    │
    ├─ Load document (PyPDF/Docx)
    ├─ Split into chunks
    ├─ Generate embeddings (Azure OpenAI)
    ├─ Store in ChromaDB
    └─ Update DB status
```

### 2. Chat Query Flow

```
User sends message
    │
    ▼
FastAPI /chat endpoint
    │
    ▼
RAGAgent.run()
    │
    ├─ retrieve_context
    │  └─ ChromaDB similarity search
    │
    ├─ analyze_question
    │  └─ Azure OpenAI analyzes intent
    │
    └─ generate_answer
       └─ Azure OpenAI generates response
    │
    ▼
Save to database
    │
    ├─ User message
    ├─ Assistant message
    └─ Source references
    │
    ▼
Return to user
```

## Technology Choices

### Why FastAPI?
- Async support for high performance
- Automatic API documentation
- Built-in validation with Pydantic
- Modern Python features

### Why LangGraph?
- State management for complex agents
- Multi-step reasoning
- Easy debugging
- Flexible workflow design

### Why ChromaDB?
- Simple Python API
- Good performance
- Persistent storage
- Metadata filtering

### Why PostgreSQL?
- ACID compliance
- Strong relational model
- Excellent Python support
- Production-ready

## Scalability Considerations

### Horizontal Scaling

1. **Backend**: Multiple FastAPI instances behind load balancer
2. **Database**: PostgreSQL replication
3. **Vector Store**: Distributed ChromaDB or migrate to Pinecone

### Caching Strategy

1. **Embedding Cache**: In-memory cache for common queries
2. **Database Connection Pool**: Reuse connections
3. **Response Cache**: Cache frequent queries

### Performance Optimizations

1. **Async Processing**: Background tasks for document processing
2. **Batch Operations**: Bulk embedding generation
3. **Connection Pooling**: Database and vector store
4. **Lazy Loading**: Load chunks on demand

## Security

### Authentication & Authorization
- JWT tokens (optional)
- API key validation
- Rate limiting

### Data Protection
- Input validation
- SQL injection prevention
- File upload restrictions
- CORS configuration

### Secrets Management
- Environment variables
- Azure Key Vault integration
- No hardcoded credentials

## Monitoring & Observability

### Logging
- Structured logging with python-json-logger
- Log levels: DEBUG, INFO, WARNING, ERROR
- Request/response logging

### Metrics
- Prometheus metrics
- Request latency
- Error rates
- Document processing times

### Health Checks
- Database connectivity
- Vector store status
- Azure OpenAI availability

## Deployment Options

### Docker
```bash
docker-compose up -d
```

### Kubernetes
- Helm charts available
- Horizontal pod autoscaling
- Persistent volume claims

### Cloud Platforms
- Azure App Service
- AWS ECS/EKS
- Google Cloud Run

## Future Enhancements

1. **Multi-tenancy**: User authentication and isolation
2. **Advanced Analytics**: Usage statistics dashboard
3. **Multiple Vector Stores**: Support for Pinecone, Weaviate
4. **Fine-tuning**: Custom embeddings for domain-specific use
5. **Streaming Responses**: Real-time token streaming
6. **Export/Import**: Conversation and document export
