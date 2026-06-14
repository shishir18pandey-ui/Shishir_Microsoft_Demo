# Incident Response Agent Swarm

A parallel-first AI agent swarm that investigates production incidents by dispatching five specialist agents simultaneously, correlating their findings, and producing a root cause analysis with evidence chains.

## Architecture

```
Alert → Orchestrator → [Deploy, Logs, Metrics, Dependency, History] → Blackboard → Synthesis → Resolution
                              (parallel fan-out)                          ↑              ↓
                                                                         └── Round 2 ←─┘ (if confidence < 70%)
```

## Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+
- OpenRouter API key (free tier works — uses `nvidia/nemotron-3-ultra-550b-a55b:free`)

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Set your API key
cd ..
cp .env.example .env
# Edit .env and add: OPENROUTER_API_KEY=your-key-here

# Start the server (from project root)
uvicorn backend.server:app --reload --host 0.0.0.0 --port 8000
```

Run uvicorn from the project root (parent of `backend/`).

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000 and click "Trigger Incident" to start the demo.

## How It Works

1. **Alert Ingestion**: A mock incident fires (payment service error spike)
2. **Parallel Dispatch**: Orchestrator launches 5 agents simultaneously via `asyncio.gather()`
3. **Agent Analysis**: Each agent queries its mock data source and reasons about it with GPT-4o-mini
4. **Blackboard**: Findings are posted to a shared context store as they arrive
5. **Synthesis**: Orchestrator correlates findings across agents (deploy timing + log errors = causal link)
6. **Round 2** (conditional): If confidence < 70%, targeted follow-up agents are dispatched
7. **Resolution**: Root cause narrative, evidence chain, and suggested fix rendered on dashboard

## The Demo Incident

The seeded incident has a deliberate cross-agent smoking gun:
- **Deploy agent** finds: `deploy-2847` to payments-service changed `payment_validator.py` at 14:32
- **Logs agent** finds: `AttributeError: 'NoneType' object has no attribute 'currency_code'` in `payment_validator.py:142` starting at 14:35
- **Neither alone is conclusive** — but the orchestrator correlates the timing + file match → high-confidence root cause

## Project Structure

```
├── backend/
│   ├── agents/           # Five specialist agents
│   ├── core/             # Orchestrator, blackboard, models
│   ├── mock_data/        # Seeded incident data (logs, deploys, metrics, etc.)
│   ├── server.py         # FastAPI + WebSocket server
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/   # AgentCard, ResolutionPanel, Timeline, etc.
│   │   └── App.jsx       # Main dashboard
│   └── package.json
└── README.md
```
