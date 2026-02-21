# AI Legal Risk Advisor

⚖️ AI-Powered Contract Analysis & Risk Assessment

## Overview

AI Legal Risk Advisor is a full-stack application that uses AI to analyze legal contracts and identify potential risks. It detects risky clauses, ambiguities, financial exposure, termination risks, and compliance gaps.

## Features

- **Contract Analysis** - AI-powered analysis of legal contracts
- **Risk Detection** - Identifies risky clauses and potential issues
- **Financial Impact Assessment** - Evaluates potential financial exposure
- **Negotiation Suggestions** - Provides actionable negotiation recommendations
- **Redline Recommendations** - Suggests specific clause changes
- **Compliance Checklist** - Verifies essential contract provisions

## Tech Stack

- **Backend**: Django REST Framework + Python
- **Frontend**: React + Vite + Tailwind CSS
- **Database**: PostgreSQL
- **AI**: Google Gemini API (with fallback to rule-based analysis)
- **Container**: Docker

## Prerequisites

- Python 3.11+
- Docker & Docker Compose
- Node.js 20+
- Gemini API Key (optional - falls back to algorithmic analysis)

## Quick Start

### 1. Clone and Configure

```
bash
# Copy environment file
cp .env.example .env

# Edit .env and add your Gemini API key (optional)
GEMINI_API_KEY=your-gemini-api-key-here
```

Get your Gemini API key from: https://aistudio.google.com/app/apikey

### 2. Run with Docker

```
bash
# Build and run all services
docker-compose up -d

# Or build first then run
docker-compose build
docker-compose up
```

### 3. Access the Application

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **Django Admin**: http://localhost:8000/admin

### 4. Run Locally (Without Docker)

#### Backend

```
bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Start server
python manage.py runserver
```

#### Frontend

```
bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/contracts/analyze` | Analyze contract text |
| GET | `/api/contracts/status` | Check service status |
| GET | `/api/contracts/history` | Get analysis history |
| GET | `/api/contracts/<id>` | Get analysis detail |

### Example Request

```
bash
curl -X POST http://localhost:8000/api/contracts/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "contract_title": "Service Agreement",
    "contract_text": "Your contract text here..."
  }'
```

### Example Response

```
json
{
  "analysis_id": 1,
  "risk_level": "medium",
  "financial_impact": "Medium financial exposure detected...",
  "negotiation_suggestions": [
    "Negotiate liability caps",
    "Add mutual termination rights"
  ],
  "redline_recommendations": [
    "Add liability cap to indemnification clause"
  ],
  "compliance_checklist": [
    {"item": "Governing Law", "status": "pass", "notes": "..."}
  ],
  "risk_clauses": [
    {
      "clause_type": "indemnification",
      "severity": "high",
      "description": "Unlimited indemnification liability",
      "recommendation": "Negotiate caps on indemnification"
    }
  ]
}
```

## Project Structure

```
ai-legal-risk-advisor/
├── backend/
│   ├── legal_advisor/     # Django project settings
│   ├── legal/             # Legal app (models, views, AI service)
│   ├── manage.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── App.tsx        # Main React component
│   │   ├── types.ts       # TypeScript types
│   │   └── main.tsx       # Entry point
│   ├── package.json
│   ├── vite.config.ts
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

## Analysis Output

The AI provides comprehensive contract analysis including:

1. **Risk Level** (Low/Medium/High) - Overall contract risk assessment
2. **Financial Impact** - Potential monetary exposure analysis
3. **Negotiation Suggestions** - Actionable recommendations
4. **Redline Recommendations** - Specific clause modifications
5. **Compliance Checklist** - Essential contract provisions verification

## Fallback Mode

If no Gemini API key is provided, the application uses a rule-based fallback system that:
- Detects keywords related to legal risks
- Identifies common problematic clauses
- Provides recommendations based on established legal principles

## License

MIT
