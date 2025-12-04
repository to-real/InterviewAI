# InterviewAI Backend API

Complete AI-powered interview preparation system backend with 4-agent MetaGPT workflow.

## 🎯 Overview

InterviewAI backend provides a complete REST API for AI-driven interview preparation using 4 specialized agents:

1. **Alice (ResumeAnalyzer)**: Analyzes resumes and identifies strengths/weaknesses
2. **Bob (Interviewer)**: Generates contextual interview questions
3. **Carol (Scorer)**: Provides multi-dimensional evaluation of answers
4. **David (CareerAdvisor)**: Generates personalized career advice

## 🏗️ Architecture

```
Frontend (Next.js) → FastAPI Routes → InterviewService → SessionManager → MetaGPT Agents → OpenRouter (Claude)
```

### Core Components

- **OpenRouter Provider**: Custom LLM provider for MetaGPT integration
- **SessionManager**: In-memory session management (MVP)
- **InterviewService**: Orchestrates 4-agent workflow
- **FastAPI Routes**: RESTful API endpoints

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.10+
- OpenRouter API key (get one at [openrouter.ai](https://openrouter.ai))
- Git

### 2. Installation

```bash
# Clone the repository
git clone <repository-url>
cd InterviewAI/backend

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your OpenRouter API key
```

### 3. Configuration

Create a `.env` file with:

```env
# Required: OpenRouter API Key
OPENROUTER_API_KEY=sk-or-v1-your-actual-api-key-here

# Optional: Override defaults
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=True
LOG_LEVEL=INFO
CORS_ORIGINS=http://localhost:3000
```

### 4. Run the Server

```bash
# Start the API server
python main.py

# Or use uvicorn directly
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at `http://localhost:8000`

### 5. Test the Installation

```bash
# Run the integration test
python simple_test.py

# Or visit the API docs
open http://localhost:8000/docs
```

## 📡 API Documentation

### Base URL
```
http://localhost:8000/api/interview
```

### Core Endpoints

#### Start Interview
```http
POST /api/interview/start
Content-Type: application/json

{
  "resume_text": "Your resume content here...",
  "target_position": "ai_pm_junior",
  "user_id": "optional_user_id"
}
```

**Response:**
```json
{
  "session_id": "uuid-string",
  "resume_analysis": {...},
  "first_question": {
    "question": "Generated question",
    "category": "opening",
    "purpose": "Why this question",
    "expected_points": ["points"],
    "difficulty": 3
  },
  "current_round": 1,
  "total_rounds": 10
}
```

#### Submit Answer
```http
POST /api/interview/answer
Content-Type: application/json

{
  "session_id": "uuid-string",
  "round_number": 1,
  "answer": "Your answer here..."
}
```

**Response:**
```json
{
  "evaluation": {
    "scores": {
      "completeness": 8.0,
      "clarity": 7.5,
      "data_driven": 6.5,
      "technical_depth": 7.0,
      "product_thinking": 7.5
    },
    "overall_score": 7.3,
    "strengths": ["strength1", "strength2"],
    "improvement_areas": ["area1", "area2"],
    "detailed_feedback": "Detailed feedback"
  },
  "is_complete": false,
  "next_question": {...},
  "next_round": 2
}
```

#### Get Session Status
```http
GET /api/interview/session/{session_id}/status
```

#### Get Interview Report
```http
GET /api/interview/session/{session_id}/report
```

### Health Endpoints

- `GET /health` - Overall health check
- `GET /api/interview/health` - Interview service health check

## 🧪 Testing

### Run Integration Tests

```bash
# Simple service tests (no API key required for basic tests)
python simple_test.py

# Full API tests (requires OpenRouter API key)
python test_api_integration.py
```

### Manual Testing with cURL

```bash
# 1. Start interview
curl -X POST "http://localhost:8000/api/interview/start" \
  -H "Content-Type: application/json" \
  -d '{
    "resume_text": "John Doe - Software Engineer with 3 years experience in AI/ML",
    "target_position": "ai_pm_junior"
  }'

# 2. Submit answer (replace SESSION_ID and use actual session_id from step 1)
curl -X POST "http://localhost:8000/api/interview/answer" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "SESSION_ID",
    "round_number": 1,
    "answer": "I worked on a recommendation system that improved user engagement by 25%."
  }'

# 3. Get session status
curl -X GET "http://localhost:8000/api/interview/session/SESSION_ID/status"
```

## 🔧 Development

### Project Structure

```
backend/
├── main.py                 # FastAPI application entry point
├── config/
│   └── settings.py         # Configuration management
├── services/
│   ├── openrouter_provider.py    # OpenRouter LLM provider
│   ├── session_manager.py        # Session management
│   └── interview_service.py      # 4-agent orchestration
├── api/
│   └── interview.py              # API routes
├── models/                 # Pydantic data models
├── agents/                 # MetaGPT agents
├── utils/                  # Utility functions
└── tests/                  # Test files
```

### Adding New Features

1. **New API endpoints**: Add to `api/interview.py`
2. **New services**: Create in `services/` directory
3. **New agents**: Add to `agents/` directory
4. **Data models**: Add to `models/` directory

### Code Quality

- Use type hints (Python 3.10+)
- Follow PEP 8 style guidelines
- Add docstrings to all public functions
- Write tests for new features

## 🔒 Security

### API Key Management

- Never commit API keys to version control
- Use environment variables for sensitive configuration
- Rotate API keys regularly

### Rate Limiting

Currently not implemented in MVP, but consider adding:
- Per-user rate limiting
- Daily cost limits
- Concurrent session limits

## 📊 Monitoring

### Logging

Logs are configured to output to console with structured format:
- Level: INFO, WARNING, ERROR
- Format: Timestamp + Level + Message
- Services: All major components have logging

### Metrics

Currently not implemented in MVP, but consider adding:
- Request counts per endpoint
- Response times
- Error rates
- LLM token usage and costs

## 🚀 Deployment

### Production Deployment

1. **Environment Setup**
   ```bash
   export OPENROUTER_API_KEY="your-production-key"
   export DEBUG=False
   export LOG_LEVEL=WARNING
   ```

2. **Using Docker**
   ```dockerfile
   FROM python:3.10-slim
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install -r requirements.txt
   COPY . .
   EXPOSE 8000
   CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
   ```

3. **Using Railway/Vercel**
   - Connect repository
   - Set environment variables
   - Deploy automatically

### Performance Considerations

- **Session Storage**: Currently in-memory (MVP). For production, consider Redis or database
- **Async Operations**: All LLM calls are async and non-blocking
- **Error Handling**: Comprehensive error handling with meaningful HTTP status codes

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run the test suite
6. Submit a pull request

## 📄 License

[Add your license here]

## 🆘 Troubleshooting

### Common Issues

1. **ImportError: No module named 'X'**
   ```bash
   pip install -r requirements.txt
   ```

2. **OpenRouter API errors**
   - Check API key is valid and has credits
   - Verify network connectivity
   - Check OpenRouter service status

3. **Session not found**
   - Sessions are stored in memory and lost on server restart
   - Check session_id is correct

4. **CORS errors**
   - Verify CORS_ORIGINS includes your frontend URL
   - Check API is running on correct port

### Debug Mode

Enable debug mode for detailed error messages:
```env
DEBUG=True
LOG_LEVEL=DEBUG
```

## 📞 Support

For issues and questions:
- Check the troubleshooting section
- Review API documentation at `/docs`
- Check test files for usage examples
- Create an issue in the repository

---

**InterviewAI Backend** - Complete AI interview preparation system powered by MetaGPT and OpenRouter.