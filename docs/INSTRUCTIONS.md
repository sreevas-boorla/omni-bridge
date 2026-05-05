# Omni-Bridge AI — Instructions to Run

## Prerequisites

- **Python 3.11+** — [python.org/downloads](https://python.org/downloads)
- **Node.js 18+** — [nodejs.org](https://nodejs.org)
- **Git** — [git-scm.com](https://git-scm.com)
- **(Optional)** Docker Desktop — for containerized deployment
- **(Optional)** Groq API Key — free at [console.groq.com](https://console.groq.com)

---

## Option A: Run Locally (Recommended for Demo)

### Step 1: Clone the Repository

```bash
git clone https://github.com/sreevas-boorla/omni-bridge.git
cd omni-bridge
```

### Step 2: Start Mock APIs (Terminal 1)

```bash
cd mock-apis
npm install
node server.js
```

You should see:
```
🏛️  Omni-Bridge Mock APIs — Running
📍 Port: 3001
```

### Step 3: Start Backend (Terminal 2)

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

You should see:
```
Uvicorn running on http://0.0.0.0:8000
Application startup complete.
```

### Step 4: Start Frontend (Terminal 3)

```bash
cd frontend
npm install
npx vite --host 0.0.0.0
```

You should see:
```
VITE ready
➜  Local: http://localhost:5173/
```

### Step 5: Open the Dashboard

Open your browser to: **http://localhost:5173**

---

## Option B: Run with Docker Compose

```bash
git clone https://github.com/sreevas-boorla/omni-bridge.git
cd omni-bridge
cp .env.example .env
# (Optional) Add your GROQ_API_KEY to .env
docker compose up --build
```

Services will be available at:
- Dashboard: http://localhost:5173
- API Docs: http://localhost:8000/docs
- Mock APIs: http://localhost:3001

---

## Optional: Enable LLM-Powered Semantic Scoring

1. Get a free API key at [console.groq.com](https://console.groq.com)
2. Create a `.env` file in the project root:
   ```
   GROQ_API_KEY=your_key_here
   ```
3. Restart the backend — it will auto-detect the key

Without the API key, the system works using fuzzy string matching (abbreviation expansion + word overlap). With the key, semantic accuracy jumps from ~84% to ~94%.

---

## Demo Walkthrough

### 1. Schema Translation
- Open http://localhost:5173
- Click **"Schema Mapper"** in the navigation bar
- Click **"Load Demo"** (top-right) to load sample schemas
- Click **"Run Semantic Translation"** — watch 10 fields get mapped with confidence scores
- Click **"Translate Sample Record"** to see actual data translation

### 2. Validation Queue
- Click **"Validation Queue"** — see flagged low-confidence mappings
- Click **"Approve All"** or **"Edit"** individual fields

### 3. Conflict Resolution
- Click **"Conflict Log"**
- Click **"Demo Conflict"** (top-right)
- Click **"Resolve Conflict"** — see SWS-timestamp-wins in action

### 4. API Documentation
- Open http://localhost:8000/docs — interactive Swagger UI
- Test any endpoint directly from the browser

---

## Project Structure

```
omni-bridge/
├── backend/           # Python FastAPI + LangGraph
│   └── app/
│       ├── agent/     # LangGraph state graph & nodes
│       ├── models/    # Pydantic schemas
│       ├── routes/    # API endpoints (translate, validate, conflict)
│       └── services/  # Similarity scoring, conflict resolution, store
├── frontend/          # React + Vite + Tailwind CSS v4
│   └── src/
│       ├── components/  # Dashboard, SchemaMapper, ValidationQueue, ConflictLog
│       └── services/    # API client
├── mock-apis/         # Express mock government systems
│   ├── routes/        # Legacy System A, SWS System B
│   └── data/          # Sample records (Karnataka land registration)
├── docs/              # Presentation & documentation
├── docker-compose.yml
└── README.md
```

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `npm` script error on Windows | Use `powershell -ExecutionPolicy Bypass -Command "npm install"` |
| Backend Unicode error | Already fixed — ASCII output for Windows consoles |
| Port already in use | Kill the process: `netstat -ano \| findstr :8000` then `taskkill /PID <id> /F` |
| Frontend can't reach backend | Ensure backend is running on port 8000 before starting frontend |
