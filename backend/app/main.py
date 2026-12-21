from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Smart City AI Platform API", description="Decision support for smart water infrastructure and connected cities.", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"], allow_credentials=False, allow_methods=["GET"], allow_headers=["Content-Type"])

@app.get("/", tags=["system"])
def root() -> dict[str, str]:
    return {"name": "Smart City AI Platform", "focus": "Smart Water & Dams", "status": "foundation", "docs": "/docs"}

@app.get("/health/live", tags=["health"])
def liveness() -> dict[str, str]:
    return {"status": "alive"}

@app.get("/health/ready", tags=["health"])
def readiness() -> dict[str, str]:
    # Add dependency probes when database and broker adapters are implemented.
    return {"status": "ready", "dependencies": "not_yet_probed"}
