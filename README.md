# 🔭 CoupLens — Supply Chain Disruption Intelligence

> An AI-powered logistics intelligence dashboard that models e-commerce supply chains as weighted graphs, runs Dijkstra's algorithm to rank optimal delivery routes, and leverages Claude (LLM) for strategic disruption analysis.

**Live Demo:** [Deploy to GitHub Pages — see instructions below]

---

## 🎯 Why This Project

Built as a portfolio project targeting **Coupang's Gen-AI Internship**. CoupLens directly mirrors Coupang's core engineering challenge: **Rocket Delivery** — multi-hub route optimization, real-time disruption handling, and last-mile fulfillment intelligence. It demonstrates every required and preferred skill from the job description.

---

## 🛠️ Skills Demonstrated

| Skill | How It's Demonstrated |
|---|---|
| **Data Structures & Algorithms** | Weighted directed graph + Dijkstra's shortest-path (priority queue, relaxation, pruning) |
| **OOP Design** | `RouteNode`, `SupplyGraph`, `DisruptionMatrix`, `ShipmentScenario` classes with encapsulation |
| **Gen-AI / LLM Integration** | Claude API with structured prompt engineering and JSON output parsing |
| **JavaScript / Frontend** | Vanilla JS with component-style architecture, Chart.js visualizations |
| **Database Fundamentals** | SQL-style schema design in OOP data model; relational node-edge structure |
| **Python Backend (extension)** | `backend/app.py` — FastAPI server for production deployment |
| **Cloud Deployment** | GitHub Pages (static) or Netlify (zero-config) |
| **Docker** | `Dockerfile` included for containerized FastAPI backend |

---

## 🏗️ Architecture

```
CoupLens
├── index.html          ← Single-file frontend (JS OOP + Chart.js + Claude API)
├── backend/
│   ├── app.py          ← FastAPI backend (Python, production variant)
│   ├── graph.py        ← Graph + Dijkstra implementation in Python
│   ├── models.py       ← Pydantic data models
│   └── requirements.txt
├── Dockerfile          ← Container for backend deployment
└── README.md
```

### Core Algorithm — Dijkstra on Supply Network

```
Logistics Network = Weighted Directed Graph
  Nodes  = Ports, Airports, Fulfillment Centers
  Edges  = Shipping lanes (weighted by cost × disruption factor × volume penalty)

Dijkstra finds minimum-cost paths from origin → destination.
Results are fed into Claude API for strategic AI reasoning.
```

---

## 🚀 Quick Start

### Option 1: Open Directly (Static)
```bash
# Just open index.html in any browser — no server needed
open index.html
```

### Option 2: Deploy to GitHub Pages
```bash
git init
git add .
git commit -m "feat: CoupLens supply chain intelligence dashboard"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/couplens.git
git push -u origin main
# Then: GitHub repo Settings → Pages → Deploy from main branch
```

### Option 3: Run FastAPI Backend (Python)
```bash
cd backend
pip install -r requirements.txt
uvicorn app:app --reload
# API at http://localhost:8000
```

### Option 4: Docker
```bash
docker build -t couplens-backend .
docker run -p 8000:8000 -e ANTHROPIC_API_KEY=sk-ant-... couplens-backend
```

---

## 🤖 Gen-AI Integration

CoupLens uses **prompt engineering** to structure LLM output:

```
System: "You are a supply chain intelligence analyst..."
User:   "Scenario: [product, route, volume, risk_score, dijkstra_paths]
         Provide: RISK ASSESSMENT / ROUTE STRATEGY / WAREHOUSE RECOMMENDATION
         + RECOMMENDATIONS_JSON [...]"
```

The model output is parsed deterministically — JSON block extracted, main text typewriter-rendered. This pattern mirrors production LLM pipelines (LangChain-style structured output).

---

## 📊 Data Model

```javascript
class RouteNode          // Warehouse / Port / Airport node
class SupplyGraph        // Weighted directed graph with Dijkstra
class DisruptionMatrix   // Risk scoring matrix for 6 disruption factors
class ShipmentScenario   // Orchestrates analysis (OOP composition pattern)
```

---

## 🔑 API Key

Add your Anthropic API key in the UI (stored in memory only, never persisted). Without a key, a curated demo output is shown — the app is fully functional either way.

Get a key at: https://console.anthropic.com

---

## 📦 Tech Stack

- **Frontend:** Vanilla JavaScript (ES6+ classes), HTML5, CSS3
- **Algorithm:** Dijkstra's shortest path (priority queue implementation)
- **AI/LLM:** Anthropic Claude API (claude-sonnet-4) via direct browser fetch
- **Charts:** Chart.js 4.x
- **Backend (extension):** Python 3.11, FastAPI, Pydantic
- **Deployment:** GitHub Pages / Netlify / Docker

---

## 📁 Coupang Relevance

> "Born out of an obsession to make shopping, eating, and living easier than ever" — Coupang

CoupLens directly models Coupang's **Rocket Delivery** infrastructure problem:
- Multi-hub route optimization across Korean, Chinese, and Japanese logistics corridors
- Real-time disruption handling (weather, port congestion, labor strikes)
- AI-assisted warehouse placement strategy
- Volume-aware routing with dynamic cost penalties

---

*Built for Coupang Gen-AI Internship 2026 application*
