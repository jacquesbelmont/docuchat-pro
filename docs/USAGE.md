# Usage Guide

## Quick Start

### 1. Start the Application

```bash
# Using Docker Compose (recommended)
docker-compose up -d

# Or manually
# Terminal 1 - Backend
uvicorn src.api.main:app --reload

# Terminal 2 - Frontend
cd frontend && npm start
```

### 2. Access the Application

- Frontend: http://localhost:3000
- API Documentation: http://localhost:8000/docs
- Health Check: http://localhost:8000/api/v1/health

## Step-by-Step Tutorial

### Upload Your First Document

1. Navigate to the **Documents** page
2. Click "Choose File" and select a PDF, DOCX, or TXT file
3. Click "Upload"
4. Wait for the document to be processed (status will change to "completed")

### Start a Conversation

1. Navigate to the **Chat** page
2. (Optional) Select specific documents from the sidebar
3. Type your question in the input field
4. Press Enter or click the send button
5. View the AI's response with source citations

### Example Queries

```
❓ "What is the main topic of this document?"
❓ "Summarize the key points from page 5"
❓ "What does the document say about [specific topic]?"
❓ "Compare the information in document A and document B"
❓ "Extract all dates mentioned in the document"
```

## API Usage

### Using cURL

#### Upload Document

```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -F "file=@/path/to/document.pdf"
```

#### List Documents

```bash
curl "http://localhost:8000/api/v1/documents"
```

#### Chat

```bash
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is this document about?",
    "document_ids": ["doc-id-here"],
    "temperature": 0.7
  }'
```

#### Delete Document

```bash
curl -X DELETE "http://localhost:8000/api/v1/documents/{document_id}"
```

### Using Python

```python
import requests

API_URL = "http://localhost:8000/api/v1"

# Upload document
with open("document.pdf", "rb") as f:
    response = requests.post(
        f"{API_URL}/documents/upload",
        files={"file": f}
    )
    document = response.json()
    print(f"Uploaded: {document['id']}")

# Chat
response = requests.post(
    f"{API_URL}/chat",
    json={
        "message": "What is this document about?",
        "document_ids": [document['id']],
        "temperature": 0.7
    }
)
chat_response = response.json()
print(f"Answer: {chat_response['message']}")
print(f"Sources: {len(chat_response['sources'])}")
```

### Using JavaScript

```javascript
const API_URL = 'http://localhost:8000/api/v1';

// Upload document
const uploadDocument = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await fetch(`${API_URL}/documents/upload`, {
    method: 'POST',
    body: formData
  });
  
  return await response.json();
};

// Chat
const chat = async (message, documentIds) => {
  const response = await fetch(`${API_URL}/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      message,
      document_ids: documentIds,
      temperature: 0.7
    })
  });
  
  return await response.json();
};

// Usage
const file = document.getElementById('file-input').files[0];
const doc = await uploadDocument(file);
const result = await chat('What is this about?', [doc.id]);
console.log(result.message);
```

## Advanced Features

### Conversation History

The system automatically maintains conversation history. Each conversation has a unique ID that persists across messages.

```python
# First message creates a conversation
response1 = requests.post(f"{API_URL}/chat", json={
    "message": "What is the main topic?"
})
conversation_id = response1.json()['conversation_id']

# Continue the conversation
response2 = requests.post(f"{API_URL}/chat", json={
    "message": "Tell me more about that",
    "conversation_id": conversation_id
})

# Get conversation history
history = requests.get(f"{API_URL}/chat/history/{conversation_id}")
```

### Source Citations

Every answer includes source citations showing which document chunks were used:

```json
{
  "message": "The document discusses AI...",
  "sources": [
    {
      "content": "AI is a technology...",
      "document_id": "doc123",
      "document_name": "ai_intro.pdf",
      "page_number": 3,
      "relevance_score": 0.95
    }
  ]
}
```

### Temperature Control

Adjust the AI's creativity (0.0 = deterministic, 2.0 = very creative):

```python
# Conservative, factual responses
chat(message="What are the facts?", temperature=0.0)

# Balanced (default)
chat(message="Explain this topic", temperature=0.7)

# Creative interpretations
chat(message="What could this mean?", temperature=1.5)
```

### Document Filtering

Focus on specific documents:

```python
# Query all documents
chat(message="What is AI?", document_ids=None)

# Query specific documents
chat(message="Compare these approaches", 
     document_ids=["doc1", "doc2"])

# Query single document
chat(message="Summarize this", document_ids=["doc1"])
```

## Best Practices

### 1. Document Preparation

- **Use clear, well-formatted documents**: PDFs with selectable text work best
- **Avoid scanned images**: Use OCR first if needed
- **Keep documents focused**: Separate large documents into logical sections
- **Use descriptive filenames**: Easier to identify in the UI

### 2. Asking Questions

- **Be specific**: "What does page 5 say about machine learning?" vs "Tell me about ML"
- **Reference context**: "Based on the introduction, what is..."
- **Ask follow-up questions**: Build on previous answers
- **Request sources**: "Where does it mention this?"

### 3. Managing Documents

- **Delete unused documents**: Improves search performance
- **Wait for processing**: Check status before querying
- **Group related docs**: Upload related documents together
- **Regular cleanup**: Remove outdated documents

### 4. Performance Tips

- **Limit document scope**: Select specific documents when possible
- **Use appropriate chunk size**: Default 1000 works for most cases
- **Monitor processing times**: Check logs for slow queries
- **Cache frequently accessed data**: Embeddings are cached automatically

## Troubleshooting

### Document Not Processing

```bash
# Check logs
docker-compose logs backend

# Verify file format
file document.pdf

# Check file size
ls -lh document.pdf
```

### No Results from Query

- Ensure documents are fully processed (status: "completed")
- Try broader questions
- Check if document IDs are correct
- Verify documents contain relevant information

### Slow Response Times

- Reduce number of chunks retrieved (default: 5)
- Use more specific queries
- Select specific documents instead of "all"
- Check Azure OpenAI quota/limits

### Error Messages

- **"Document not found"**: Check document ID
- **"File too large"**: Max 10MB by default
- **"Invalid file type"**: Only PDF, DOCX, TXT supported
- **"Processing failed"**: Check logs for details

## Tips for Better Results

1. **Context Matters**: Provide context in your questions
2. **Follow Up**: Build on previous answers
3. **Be Specific**: "What are the three main points?" vs "Tell me about this"
4. **Use Examples**: "Like in the introduction, what about..."
5. **Verify Sources**: Check the source citations
6. **Iterate**: Rephrase if the answer isn't what you expected

## Example Use Cases

### 1. Research Paper Analysis

```
Upload: research_paper.pdf
Query: "What is the main research question?"
Query: "What methodology did they use?"
Query: "What were the key findings?"
Query: "What are the limitations mentioned?"
```

### 2. Contract Review

```
Upload: contract.pdf
Query: "What are the key terms and conditions?"
Query: "What are the payment terms?"
Query: "Are there any termination clauses?"
Query: "What are the party's obligations?"
```

### 3. Meeting Notes Summary

```
Upload: meeting_notes.docx
Query: "What were the main decisions made?"
Query: "What are the action items?"
Query: "Who is responsible for what?"
Query: "What are the next steps?"
```

### 4. Technical Documentation

```
Upload: api_docs.pdf
Query: "How do I authenticate?"
Query: "What are the available endpoints?"
Query: "Show me an example request"
Query: "What are the error codes?"
```

## Support

For issues or questions:

1. Check the [Installation Guide](./INSTALLATION.md)
2. Review the [Architecture Documentation](./ARCHITECTURE.md)
3. Open an issue on GitHub
4. Check the API documentation at `/docs`
