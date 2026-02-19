# SentinelAI - Real-Time Due Diligence Intelligence

![SentinelAI](https://img.shields.io/badge/AI-Due%20Diligence-purple)
![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)

An AI-powered multi-agent system for automated due diligence analysis. SentinelAI performs comprehensive risk assessments on companies, startups, and entities using real-time web intelligence.

## 🎯 Features

- **Multi-Agent Architecture**: 8 specialized AI agents working in concert
- **Real-Time Intelligence**: Live web search using You.com API
- **Comprehensive Risk Analysis**: Legal, Financial, Governance, Reputation, and Operational risk scoring
- **Contradiction Detection**: Identifies conflicting information across sources
- **Beautiful UI**: Modern, minimalist dark-themed interface
- **RESTful API**: Full-featured API for integration
- **Source Citations**: All findings linked to original sources

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- You.com API key ([Get one here](https://you.com/platform))

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/Jersonnn/sentinelai.git
cd sentinelai
```

2. **Install dependencies**
```bash
pip install fastapi uvicorn httpx python-dotenv sqlalchemy aiosqlite requests redis python-dateutil pydantic pydantic-settings
```

3. **Configure environment**
```bash
cp .env.example .env
# Edit .env and add your You.com API key
```

4. **Run the server**
```bash
python -m uvicorn app.main:app --reload
```

5. **Open the UI**
```
http://localhost:8000
```

## 📖 Usage

### Web Interface

1. Navigate to `http://localhost:8000`
2. Enter an entity name (company, person, project)
3. Click "Analyze"
4. View comprehensive risk assessment with:
   - Overall risk score (0-10)
   - Risk breakdown by category
   - Positive signals and risk indicators
   - Source citations
   - Contradictions detected

### API

**Analyze an entity:**
```bash
curl -X POST "http://localhost:8000/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d '{"entity_name": "Stripe"}'
```

**Response:**
```json
{
  "company_name": "Stripe",
  "risk_score": 5.9,
  "risk_level": "High",
  "confidence_score": 0.76,
  "summary": "Stripe presents a High risk profile...",
  "risk_breakdown": {
    "legal_risk": [...],
    "financial_risk": [...],
    "reputation_risk": [...],
    "governance_risk": [...],
    "operational_risk": [...]
  },
  "positive_signals": [...],
  "contradictions_detected": [...],
  "recommendation": "⚠️ PROCEED WITH CAUTION...",
  "citations": [...]
}
```

## 🏗️ Architecture

SentinelAI uses a multi-agent pipeline:

1. **Orchestrator** - Coordinates the analysis workflow
2. **Query Expander** - Generates targeted search queries
3. **Search Agent** - Executes web searches via You.com API
4. **Evidence Extractor** - Extracts structured risk signals
5. **Risk Categorizer** - Classifies risks by type
6. **Risk Scorer** - Calculates weighted risk scores
7. **Contradiction Detector** - Identifies conflicting claims
8. **Report Generator** - Produces final analysis report

### Risk Scoring Model

Weighted risk categories:
- **Legal**: 30%
- **Financial**: 25%
- **Reputation**: 20%
- **Governance**: 15%
- **Operational**: 10%

Risk levels:
- **Low**: 0.0 - 2.9
- **Moderate**: 3.0 - 5.4
- **High**: 5.5 - 7.4
- **Critical**: 7.5 - 10.0

## 🔧 Configuration

### Environment Variables

```bash
# Required
YOU_API_KEY=your_you_api_key_here

# Optional
DEMO_MODE=false                    # Enable mock data for testing
DATABASE_URL=sqlite+aiosqlite:///./sentinelai.db
REDIS_URL=redis://localhost:6379/0  # Optional caching
CACHE_TTL=3600
ENVIRONMENT=development
LOG_LEVEL=INFO
RATE_LIMIT_PER_MINUTE=10
```

### Demo Mode

Test the UI without an API key:
```bash
DEMO_MODE=true
```

## 📁 Project Structure

```
sentinelai/
├── app/
│   ├── agents/           # AI agent implementations
│   ├── api/              # FastAPI routes
│   ├── core/             # Configuration
│   ├── db/               # Database models
│   ├── models/           # Pydantic schemas
│   └── services/         # Business logic
├── frontend/             # Web UI
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── .env.example          # Environment template
├── requirements.txt      # Python dependencies
└── README.md
```

## 🛠️ Development

### Running Tests

```bash
python test_api.py
```

### Code Style

The project follows PEP 8 guidelines with:
- Type hints for all functions
- Docstrings for classes and methods
- Async/await for I/O operations

## 🔒 Security & Privacy

- No data is stored permanently (optional SQLite for history)
- API keys are never logged or exposed
- All external requests use HTTPS
- Redis caching is optional and can be disabled

## 📊 API Documentation

Interactive API docs available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📝 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- Powered by [You.com Search API](https://you.com/platform)
- Inspired by modern due diligence practices

## 📧 Support

For issues and questions:
- Open an issue on GitHub
- Check existing documentation
- Review API examples

---

**Note**: This tool provides automated analysis based on publicly available information. Always conduct thorough independent verification for critical decisions.
