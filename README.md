# VideoForge 🎬

An AI-powered video creation platform that enables users to research topics, generate scripts, create storyboards, and edit videos with a professional timeline-based editor.

## Features

- 🔍 **AI Research** - Automatic topic research and content summarization
- 📝 **Script Generation** - AI-powered script writing with scene breakdown
- 🎨 **Storyboard Creation** - Visual scene planning with AI-generated images
- 👤 **Character Consistency** - Maintains character appearance across scenes
- 🎬 **Professional Video Editor** - Timeline-based editor with advanced features
- 🎵 **Audio Tools** - Voice generation, music, sound effects
- 🎥 **Multiple Categories** - Explainer, Cartoon, History, Book Summary, etc.
- 📤 **Export** - MP4 export with customizable settings

## Tech Stack

**Frontend:**
- Next.js 15 + React 19 + TypeScript
- Tailwind CSS v4
- Framer Motion + GSAP
- Fabric.js (Canvas)
- Zustand (State Management)

**Backend:**
- FastAPI (Python)
- PostgreSQL + SQLAlchemy
- Redis (Caching + Message Queue)
- Celery (Background Tasks)
- FFmpeg (Video Processing)

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Node.js 20+ (for local development)
- Python 3.12+ (for local development)

### Run with Docker

```bash
# Start all services
docker-compose up -d

# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Development Mode

```bash
# Start infrastructure services
docker-compose up -d postgres redis

# Backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn src.main:app --reload --port 8000

# Frontend (in new terminal)
cd frontend
npm install
npm run dev
```

## Project Structure

```
videoforge/
├── frontend/           # Next.js application
├── backend/            # FastAPI application
├── worker/             # Celery workers
├── shared/             # Shared types and utilities
└── docker-compose.yml  # Infrastructure orchestration
```

## Environment Variables

Copy `.env.example` to `.env` and configure:

- `DATABASE_URL` - PostgreSQL connection
- `REDIS_URL` - Redis connection
- `OPENAI_API_KEY` - For AI features
- `ELEVENLABS_API_KEY` - For voice generation
- And more...

## License

MIT License - see LICENSE file for details.
