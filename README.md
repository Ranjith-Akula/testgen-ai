# RAG Test Generator

A full-stack application for generating test cases and quizzes from uploaded documents using RAG (Retrieval-Augmented Generation) and multiple LLM providers.

## Features

- **Document Upload**: Upload PDF, TXT, MD, or DOCX files
- **RAG-Powered Chat**: Chat with your documents using semantic search
- **Test Case Generation**: Generate multiple-choice, true/false, and short-answer questions
- **Multiple LLM Providers**: Support for OpenAI, Anthropic, Google Gemini, and Cohere
- **Export Options**: Export quizzes to JSON or CSV format
- **Modern UI**: Clean React frontend with Vite

## Tech Stack

### Backend
- FastAPI (Python web framework)
- LangChain (RAG orchestration)
- ChromaDB (Vector database)
- Sentence Transformers (Embeddings)
- Multi-provider LLM support

### Frontend
- React 18
- Vite (Build tool)
- React Router
- TanStack Query
- Lucide Icons

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Copy `.env.example` to `.env` and configure your API keys:
```bash
cp ../.env.example .env
```

5. Run the server:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Run the development server:
```bash
npm run dev
```

4. Open http://localhost:5173 in your browser

### Docker Setup

```bash
docker-compose up --build
```

## API Endpoints

### Documents
- `POST /api/documents/upload` - Upload a document
- `GET /api/documents/list` - List all documents
- `DELETE /api/documents/delete/{filename}` - Delete a document
- `GET /api/documents/search` - Search documents

### Chat
- `POST /api/chat/chat` - Chat with documents
- `POST /api/chat/chat/stream` - Stream chat response
- `POST /api/chat/generate-test-cases` - Generate test cases
- `GET /api/chat/providers` - List available providers

### Export
- `POST /api/export/export` - Export test cases
- `POST /api/export/preview` - Preview export

## Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| OPENAI_API_KEY | OpenAI API key | - |
| ANTHROPIC_API_KEY | Anthropic API key | - |
| GOOGLE_API_KEY | Google API key | - |
| COHERE_API_KEY | Cohere API key | - |
| DEFAULT_PROVIDER | Default LLM provider | openai |
| CHUNK_SIZE | RAG chunk size | 1000 |
| CHUNK_OVERLAP | RAG chunk overlap | 200 |

## Project Structure

```
.
├── backend/
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration
│   ├── routers/             # API routers
│   ├── services/            # Business logic
│   │   ├── providers/       # LLM providers
│   │   ├── rag_service.py   # RAG service
│   │   ├── file_parser.py   # File parsing
│   │   └── llm_service.py   # LLM orchestration
│   ├── models/              # Pydantic models
│   └── utils/               # Utilities
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── pages/           # Page components
│   │   └── services/        # API service
│   └── package.json
├── .env.example
├── docker-compose.yml
└── README.md
```

## License

MIT
