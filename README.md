# DocuChat Pro | Azure OpenAI Document RAG

**Document question-answering prototype using retrieval-augmented generation, Azure OpenAI and a Python API.**

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-238636)

## Overview

DocuChat Pro explores document ingestion, semantic retrieval and LLM-assisted analysis. The documented design combines LangChain/LangGraph workflows, ChromaDB vector retrieval, PostgreSQL metadata and a React interface. It targets PDF, DOCX and plain-text documents.

## Architecture

```mermaid
flowchart TD
 A[React UI] --> B[FastAPI]
 B --> C[LangGraph / LangChain]
 B --> D[PostgreSQL metadata]
 C --> E[ChromaDB retrieval]
 C --> F[Azure OpenAI]
```

The diagram describes the repository's intended architecture; current end-to-end functionality and production readiness have not been independently validated.

## Run locally

Prerequisites: Python 3.11+, Node.js 18+, Docker Compose and your own Azure OpenAI credentials.

```bash
git clone https://github.com/jacquesbelmont/docuchat-pro.git
cd docuchat-pro
cp .env.example .env
docker compose up -d
```

Configure the environment file before starting the services. Never commit secrets or upload confidential documents to an unverified demo.

The documented local endpoints are the frontend at http://localhost:3000, API docs at http://localhost:8000/docs, and health endpoint at http://localhost:8000/health.

## Repository structure

- `src/` — API, agents, retrieval chains, vector store and database components.
- `frontend/` — client application.
- `tests/` — automated test code.
- `docs/` — technical documentation.
- `docker-compose.yml` — service orchestration.

## Evaluation and limitations

Review the tests and run them in an isolated environment before relying on the system. Document-grounded answer quality, access controls, migration behavior and deployment reliability require independent validation. The architecture is a portfolio prototype, not evidence of production operation.

## License

[MIT](LICENSE).

[Author: Jacques Belmont](https://github.com/jacquesbelmont)
