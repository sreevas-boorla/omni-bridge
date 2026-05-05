# 🌉 Omni-Bridge AI

**Intelligent Agentic Middleware for Government System Interoperability**

> Built for the "AI for Bharat" Hackathon — Theme 2: Two-Way Interoperability between Single Window System (SWS) and Department Systems.

## 🎯 What It Does

Omni-Bridge AI is an intelligent middleware layer that **translates data between a modern Single Window System and legacy government department systems** without modifying either. Instead of brittle static field mappings, it uses a **semantic mapping engine** powered by LangGraph and LLMs.

### Key Features

| Feature | Description |
|---------|-------------|
| 🤖 **Semantic Schema Translation** | LangGraph agent analyzes field names, types, and descriptions to auto-generate mappings |
| 📊 **Confidence Scoring** | Each field mapping gets a 0-100% confidence score |
| 👤 **Human-in-the-Loop** | Mappings below 85% confidence are flagged for admin review |
| ⚡ **Conflict Resolution** | SWS-timestamp-wins rule for simultaneous updates |
| 🔄 **Two-Way Translation** | Translates data in both directions using stored mappings |

## 🏗️ Architecture

```
┌─────────────┐     ┌──────────────────────┐     ┌─────────────┐
│  Legacy      │     │   Omni-Bridge AI     │     │  SWS        │
│  System A    │◄───►│                      │◄───►│  System B   │
│  (Express)   │     │  FastAPI + LangGraph │     │  (Express)  │
│  Port 3001   │     │  Port 8000           │     │  Port 3001  │
└─────────────┘     └──────────────────────┘     └─────────────┘
                              ▲
                              │
                     ┌────────┴────────┐
                     │  React Dashboard │
                     │  Port 5173       │
                     └─────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- (Optional) Groq API key for LLM-powered mapping

### 1. Clone & Configure

```bash
cd omni-bridge-ai
cp .env.example .env
# Edit .env and add your GROQ_API_KEY (optional — works without it using fuzzy matching)
```

### 2. Launch with Docker

```bash
docker-compose up --build
```

### 3. Access the Services

| Service | URL |
|---------|-----|
| 🖥️ Dashboard | http://localhost:5173 |
| 📡 API Docs | http://localhost:8000/docs |
| 🏛️ Mock APIs | http://localhost:3001 |

## 💡 How to Demo

1. Open the **Dashboard** at http://localhost:5173
2. Navigate to **Schema Mapper**
3. Click **"Load Demo"** to pre-fill sample schemas
4. Click **"Run Semantic Translation"** — watch the LangGraph agent work
5. Review the **field mappings** with confidence scores
6. Click **"Translate Sample Record"** to see data translation in action
7. Check **Validation Queue** for any flagged mappings
8. Try **Conflict Log** → "Demo Conflict" to see resolution

## 🛠️ Tech Stack

- **Backend:** Python, FastAPI, LangGraph, LangChain, Groq
- **Frontend:** React 18, Vite, Tailwind CSS v4
- **Mock APIs:** Node.js, Express
- **Containerization:** Docker, Docker Compose

## 📁 Project Structure

```
omni-bridge-ai/
├── backend/           # FastAPI + LangGraph agent
│   └── app/
│       ├── agent/     # LangGraph state graph, nodes
│       ├── models/    # Pydantic schemas
│       ├── routes/    # API endpoints
│       └── services/  # Similarity, conflict, store
├── frontend/          # React dashboard
│   └── src/
│       ├── components/
│       └── services/
├── mock-apis/         # Express mock systems
│   ├── routes/
│   └── data/
└── docker-compose.yml
```

## 📜 License

Built with ❤️ for the AI for Bharat Hackathon.
