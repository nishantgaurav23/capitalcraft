# CapitalCraft

**AI-Powered Venture Capital Personalized Pitch Generator**

CapitalCraft is an intelligent platform that helps startup founders create tailored pitch decks for specific VCs. It uses AI to match startups with relevant investors and generates personalized pitches based on each VC's investment thesis, portfolio, and preferences.

## Features

### Completed Features

| Feature | Description |
|---------|-------------|
| **VC Database + RAG** | Vector database (ChromaDB) with 12 top VCs including Sequoia, a16z, Y Combinator, etc. Uses semantic search with OpenAI embeddings. |
| **Hybrid VC Matching** | Combines semantic similarity (40%) with feature matching (60%) for accurate VC recommendations based on sector, stage, and region. |
| **Document Upload** | Upload business plans (PDF, DOCX, TXT) and automatically extract startup information using AI. |
| **Tailored Pitch Generation** | Generate investor pitches customized for specific VCs, referencing their investment thesis and portfolio companies. |
| **Memory System** | Episodic memory (past pitches), semantic memory (uploaded documents), and VC selection history. |
| **History Panel** | View and reload previously generated pitches and uploaded documents. |
| **PDF Export** | Download generated pitches as professionally formatted PDF documents. |

### Upcoming Features

- External API integration (live VC data from web search)
- Human-in-the-loop (HITL) approval workflow

## Tech Stack

### Backend
- **FastAPI** - Python web framework
- **OpenAI GPT-4o-mini** - AI pitch generation
- **ChromaDB** - Vector database for VC matching
- **SQLite** - Memory/history storage
- **ReportLab** - PDF generation

### Frontend
- **React 18** - UI framework
- **Vite** - Build tool
- **CSS3** - Styling with modern gradients

## Project Structure

```
capitalcraft/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI endpoints
│   │   ├── data/
│   │   │   └── vc_database.json # VC data
│   │   └── services/
│   │       ├── openai_service.py    # AI pitch generation
│   │       ├── vector_db.py         # ChromaDB operations
│   │       ├── document_parser.py   # PDF/DOCX extraction
│   │       ├── memory_service.py    # History/memory
│   │       └── pdf_generator.py     # PDF export
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── components/
│   │       ├── DocumentUpload.jsx
│   │       ├── VCMatcher.jsx
│   │       ├── PitchForm.jsx
│   │       ├── PitchResult.jsx
│   │       └── HistoryPanel.jsx
│   └── package.json
└── README.md
```

## Installation

### Prerequisites
- Python 3.10+
- Node.js 18+
- OpenAI API Key

### Backend Setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create `.env` file:
```
OPENAI_API_KEY=your_openai_api_key_here
```

Run backend:
```bash
uvicorn app.main:app --reload
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

## Usage

1. Open http://localhost:5173
2. **Upload** your business plan (or skip to enter manually)
3. **Match VCs** - Enter your business idea and find relevant investors
4. **Select a VC** - Choose one to tailor your pitch
5. **Fill Details** - Review/edit extracted information
6. **Generate Pitch** - Get your AI-powered personalized pitch
7. **Download PDF** - Export as a professional document

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check |
| `/upload-document` | POST | Upload and parse business document |
| `/match-vcs` | POST | Find matching VCs based on business idea |
| `/vc/{vc_id}` | GET | Get VC details |
| `/generate-pitch` | POST | Generate tailored pitch |
| `/generate-pdf` | POST | Export pitch as PDF |
| `/memory/status` | GET | Get memory statistics |
| `/memory/pitches` | GET | Get pitch history |
| `/memory/documents` | GET | Get document history |

## Screenshots

### VC Matching
Find the best investors for your startup based on sector, stage, and business model.

### Tailored Pitch
Generate pitches customized for each VC's investment thesis and portfolio.

### PDF Export
Download professional pitch documents ready for investor meetings.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License

## Author

**Nishant Gaurav** - [@nishantgaurav23](https://github.com/nishantgaurav23)

---

Built with AI assistance from Claude
