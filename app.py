"""
CoupLens — FastAPI Backend
Demonstrates: Python OOP, REST API design, Pydantic models, async patterns
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import heapq, os, httpx, json

app = FastAPI(title="CoupLens API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── OOP Data Model ────────────────────────────────────────────────

class RouteNode:
    def __init__(self, node_id: str, name: str, node_type: str, base_delay: float, congestion: float):
        self.id = node_id
        self.name = name
        self.type = node_type  # 'port' | 'air' | 'warehouse'
        self.base_delay = base_delay
        self.congestion = congestion

    def effective_delay(self, factors: list[str]) -> float:
        mult = 1.0
        if "port_congestion" in factors and self.type == "port":
            mult += 0.4
        if "weather" in factors:
            mult += 0.2
        if "labor_strike" in factors and self.type == "warehouse":
            mult += 0.35
        return self.base_delay * mult * self.congestion


class SupplyGraph:
    """Weighted directed graph with Dijkstra's shortest-path algorithm."""
    NODES = {
        "SZX": RouteNode("SZX", "Shenzhen Port",   "port",      1.2, 1.3),
        "SHA": RouteNode("SHA", "Shanghai Port",    "port",      1.0, 1.1),
        "ICN": RouteNode("ICN", "Incheon Airport",  "air",       0.5, 1.0),
        "PUS": RouteNode("PUS", "Busan Port",       "port",      0.8, 1.05),
        "NRT": RouteNode("NRT", "Tokyo Narita",     "air",       0.6, 1.1),
        "SEL": RouteNode("SEL", "Seoul FC",         "warehouse", 0.3, 0.95),
        "BSN": RouteNode("BSN", "Busan FC",         "warehouse", 0.3, 0.9),
        "SGP": RouteNode("SGP", "Singapore Hub",    "port",      0.7, 1.2),
    }
    EDGES = [
        ("SZX","PUS",3.2), ("SZX","ICN",4.1), ("SZX","SGP",2.8),
        ("SHA","PUS",2.9), ("SHA","ICN",3.8), ("SHA","NRT",3.5),
        ("ICN","SEL",0.6), ("ICN","BSN",0.9),
        ("PUS","SEL",1.1), ("PUS","BSN",0.5),
        ("NRT","SEL",5.2), ("SGP","PUS",4.5),
    ]

    def dijkstra(self, src: str, dst: str, factors: list[str], volume: int) -> dict:
        vol_penalty = 1.3 if volume > 100000 else 1.1 if volume > 50000 else 1.0
        adj: dict[str, list] = {}
        for f, t, c in self.EDGES:
            adj.setdefault(f, []).append((t, c))

        dist = {n: float("inf") for n in self.NODES}
        dist[src] = 0
        heap = [(0.0, src, [src])]
        paths = []
        visited = set()

        while heap:
            cost, node, path = heapq.heappop(heap)
            if node in visited:
                continue
            visited.add(node)
            if node == dst:
                eta = sum(self.NODES[n].effective_delay(factors) for n in path if n in self.NODES)
                paths.append({"cost": round(cost, 2), "path": path, "eta": round(eta, 1)})
                if len(paths) >= 3:
                    break
                continue
            for neighbor, edge_cost in adj.get(node, []):
                if neighbor in visited:
                    continue
                n_node = self.NODES.get(neighbor)
                eff = edge_cost * (n_node.effective_delay(factors) if n_node else 1) * vol_penalty
                heapq.heappush(heap, (cost + eff, neighbor, path + [neighbor]))

        return {"paths": paths, "iterations": len(visited)}


class DisruptionMatrix:
    WEIGHTS = {
        "weather": 18, "geopolitical": 25, "port_congestion": 20,
        "labor_strike": 22, "demand_surge": 10, "fuel_price": 12,
    }

    def __init__(self, factors: list[str]):
        self.factors = factors

    def risk_score(self) -> int:
        return min(sum(self.WEIGHTS.get(f, 0) for f in self.factors), 99)

    def risk_level(self, score: int) -> str:
        if score > 70: return "CRITICAL"
        if score > 45: return "HIGH"
        if score > 25: return "MODERATE"
        return "LOW"


# ── Pydantic Request/Response Models ──────────────────────────────

class AnalysisRequest(BaseModel):
    product: str
    origin: str
    destination: str
    volume: int
    disruption_factors: list[str]
    api_key: Optional[str] = None

class RouteResult(BaseModel):
    cost: float
    path: list[str]
    eta: float

class AnalysisResponse(BaseModel):
    risk_score: int
    risk_level: str
    cost_index: float
    routes: list[RouteResult]
    iterations: int
    ai_analysis: Optional[str] = None


# ── Routes ────────────────────────────────────────────────────────

ORIGIN_MAP  = {"shenzhen":"SZX","shanghai":"SHA","incheon":"ICN","tokyo":"NRT","bangalore":"SZX","jakarta":"SGP"}
DEST_MAP    = {"seoul":"SEL","busan":"BSN","osaka":"PUS","singapore":"SGP","sydney":"SGP","la":"SZX"}

@app.post("/analyze", response_model=AnalysisResponse)
async def analyze(req: AnalysisRequest):
    graph  = SupplyGraph()
    matrix = DisruptionMatrix(req.disruption_factors)

    src = ORIGIN_MAP.get(req.origin, "SZX")
    dst = DEST_MAP.get(req.destination, "SEL")

    result     = graph.dijkstra(src, dst, req.disruption_factors, req.volume)
    risk_score = matrix.risk_score()
    risk_level = matrix.risk_level(risk_score)
    cost_idx   = round(result["paths"][0]["cost"], 2) if result["paths"] else 0.0

    ai_text = None
    key = req.api_key or os.getenv("ANTHROPIC_API_KEY")
    if key and result["paths"]:
        ai_text = await call_claude(req, result["paths"], risk_score, risk_level, key)

    return AnalysisResponse(
        risk_score=risk_score,
        risk_level=risk_level,
        cost_index=cost_idx,
        routes=[RouteResult(**p) for p in result["paths"]],
        iterations=result["iterations"],
        ai_analysis=ai_text,
    )


async def call_claude(req: AnalysisRequest, paths: list, risk_score: int, risk_level: str, api_key: str) -> str:
    prompt = f"""Supply chain scenario: {req.product} from {req.origin} to {req.destination},
volume {req.volume:,} units, disruptions: {', '.join(req.disruption_factors) or 'none'},
risk score {risk_score}/100 ({risk_level}), optimal ETA {paths[0]['eta']} days.

Provide: RISK ASSESSMENT, ROUTE STRATEGY, WAREHOUSE RECOMMENDATION, COST MITIGATION (2 sentences each)."""

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            "https://api.anthropic.com/v1/messages",
            headers={"x-api-key": api_key, "anthropic-version": "2023-06-01"},
            json={
                "model": "claude-sonnet-4-20250514",
                "max_tokens": 800,
                "messages": [{"role": "user", "content": prompt}],
            }
        )
    resp.raise_for_status()
    return resp.json()["content"][0]["text"]


@app.get("/health")
def health():
    return {"status": "ok", "service": "couplens-api"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
