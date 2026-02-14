# 🚀 DocuChat Pro - Advanced RAG System with Azure OpenAI

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![LangChain](https://img.shields.io/badge/LangChain-Latest-green.svg)
![Azure](https://img.shields.io/badge/Azure-OpenAI-0078D4.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

Um sistema RAG (Retrieval-Augmented Generation) completo e profissional para análise inteligente de documentos usando Azure OpenAI, LangChain/LangGraph, e bancos de dados vetoriais.

## 🎯 Características Principais

- ✅ **RAG Architecture**: Implementação completa de Retrieval-Augmented Generation
- ✅ **Azure OpenAI Integration**: Integração nativa com Azure OpenAI Service
- ✅ **Vector Database**: ChromaDB para armazenamento e busca vetorial eficiente
- ✅ **LangChain/LangGraph**: Orquestração avançada de LLMs com agentes inteligentes
- ✅ **Multi-Document Support**: Upload e processamento de PDF, DOCX, TXT
- ✅ **SQL Database**: PostgreSQL para metadados e histórico de conversas
- ✅ **Modern UI**: Interface React com Tailwind CSS
- ✅ **RESTful API**: FastAPI backend com documentação automática
- ✅ **Production Ready**: Docker, testes, CI/CD, monitoramento

## 🏗️ Arquitetura

```
┌─────────────────┐
│   React UI      │
│  (Frontend)     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   FastAPI       │
│   (Backend)     │
└────────┬────────┘
         │
    ┌────┴─────────────────────┐
    │                          │
    ▼                          ▼
┌─────────┐              ┌──────────┐
│LangGraph│              │PostgreSQL│
│ Agents  │              │ Metadata │
└────┬────┘              └──────────┘
     │
     ├─────────┐
     │         │
     ▼         ▼
┌─────────┐ ┌──────────┐
│ChromaDB │ │Azure     │
│Vectors  │ │OpenAI    │
└─────────┘ └──────────┘
```

## 📋 Requisitos Técnicos

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- Azure OpenAI API Key
- PostgreSQL 15+

## 🚀 Quick Start

### 1. Clone o repositório

```bash
git clone https://github.com/seu-usuario/docuchat-pro.git
cd docuchat-pro
```

### 2. Configure as variáveis de ambiente

```bash
cp .env.example .env
# Edite .env com suas credenciais Azure OpenAI
```

### 3. Execute com Docker Compose

```bash
docker-compose up -d
```

### 4. Acesse a aplicação

- Frontend: http://localhost:3000
- API Docs: http://localhost:8000/docs
- API Health: http://localhost:8000/health

## 🛠️ Instalação Manual

### Backend

```bash
# Criar ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows

# Instalar dependências
pip install -r requirements.txt

# Executar migrações
alembic upgrade head

# Iniciar servidor
uvicorn src.api.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## 📚 Estrutura do Projeto

```
docuchat-pro/
├── src/
│   ├── agents/           # LangGraph agents
│   │   ├── rag_agent.py
│   │   └── document_analyzer.py
│   ├── chains/           # LangChain chains
│   │   ├── qa_chain.py
│   │   └── summarization_chain.py
│   ├── vectorstore/      # Vector database logic
│   │   ├── chroma_store.py
│   │   └── embeddings.py
│   ├── database/         # SQL database
│   │   ├── models.py
│   │   └── crud.py
│   └── api/              # FastAPI endpoints
│       ├── main.py
│       ├── routes/
│       └── schemas/
├── frontend/             # React application
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   └── services/
│   └── package.json
├── tests/                # Testes unitários e integração
├── docs/                 # Documentação adicional
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

## 🔧 Funcionalidades Detalhadas

### 1. Upload e Processamento de Documentos
- Suporte para PDF, DOCX, TXT
- Chunking inteligente com overlap
- Extração de metadados
- Processamento assíncrono

### 2. Sistema RAG
- Embeddings com Azure OpenAI (text-embedding-ada-002)
- Busca semântica com ChromaDB
- Re-ranking de resultados
- Context augmentation

### 3. Agentes LangGraph
- **Document Analyzer Agent**: Análise profunda de documentos
- **Q&A Agent**: Respostas contextualizadas
- **Summary Agent**: Sumarização inteligente
- **Multi-step reasoning**: Raciocínio em múltiplas etapas

### 4. API Endpoints

```python
POST   /api/v1/documents/upload      # Upload documento
GET    /api/v1/documents              # Listar documentos
DELETE /api/v1/documents/{id}         # Deletar documento
POST   /api/v1/chat                   # Chat com RAG
GET    /api/v1/chat/history           # Histórico de conversas
POST   /api/v1/analyze                # Análise de documento
```

## 📊 Tecnologias Utilizadas

### Backend
- **FastAPI**: Framework web assíncrono
- **LangChain**: Orquestração de LLMs
- **LangGraph**: Agentes com state management
- **Azure OpenAI**: GPT-4 e text-embedding-ada-002
- **ChromaDB**: Vector database
- **PostgreSQL**: Banco relacional
- **SQLAlchemy**: ORM
- **Pydantic**: Validação de dados
- **Alembic**: Migrações de banco

### Frontend
- **React 18**: UI framework
- **TypeScript**: Type safety
- **Tailwind CSS**: Styling
- **Axios**: HTTP client
- **React Query**: Data fetching
- **React Router**: Navegação

### DevOps
- **Docker**: Containerização
- **Docker Compose**: Orquestração
- **pytest**: Testes
- **GitHub Actions**: CI/CD
- **Prometheus**: Métricas

## 🧪 Testes

```bash
# Executar todos os testes
pytest

# Com coverage
pytest --cov=src --cov-report=html

# Testes específicos
pytest tests/test_rag_agent.py -v
```

## 🔐 Segurança

- Validação de entrada com Pydantic
- Rate limiting
- Autenticação JWT (opcional)
- Sanitização de dados
- CORS configurado
- Secrets management com Azure Key Vault

## 📈 Performance

- Cache de embeddings
- Conexão pool para banco de dados
- Processamento assíncrono
- Lazy loading de documentos
- Compressão de respostas

## 🤝 Contribuindo

Contribuições são bem-vindas! Por favor:

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📝 Roadmap

- [ ] Suporte para mais formatos (Excel, CSV)
- [ ] Múltiplos vector stores (Pinecone, Weaviate)
- [ ] Fine-tuning de embeddings
- [ ] Suporte a múltiplos idiomas
- [ ] Sistema de permissões
- [ ] Analytics dashboard
- [ ] Export de conversas
- [ ] Integração com Microsoft Teams/Slack

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

## 👤 Autor

**Seu Nome**
- GitHub: [@seu-usuario](https://github.com/seu-usuario)
- LinkedIn: [Seu LinkedIn](https://linkedin.com/in/seu-perfil)

## 🙏 Agradecimentos

- Azure OpenAI pela API
- LangChain pela framework incrível
- Comunidade open-source

---

⭐ Se este projeto foi útil, considere dar uma estrela!
