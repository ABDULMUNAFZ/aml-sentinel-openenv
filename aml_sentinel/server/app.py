"""FastAPI server for AML Sentinel OpenEnv environment"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Any
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aml_sentinel.server.environment import AMLSentinelEnv
from aml_sentinel.models import Action, Observation, State

# Create FastAPI app
app = FastAPI(title="AML Sentinel OpenEnv", description="Anti-Money Laundering compliance environment")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global environment instance
env = AMLSentinelEnv()


@app.get("/health")
async def health_check():
    return {"status": "ok", "environment": "AML Sentinel", "ready": True}


@app.get("/")
async def root():
    return {
        "message": "AML Sentinel OpenEnv Server",
        "endpoints": {
            "health": "/health",
            "reset": "/reset (POST)",
            "step": "/step (POST)",
            "state": "/state (GET)"
        }
    }


@app.post("/reset")
async def reset_environment() -> Observation:
    global env
    env = AMLSentinelEnv()
    obs = env.reset()
    return obs


@app.post("/step")
async def step_environment(action: Action) -> Dict[str, Any]:
    global env
    observation, reward, done, info = env.step(action)
    return {
        "observation": observation,
        "reward": reward,
        "done": done,
        "info": info
    }


@app.get("/state")
async def get_state() -> State:
    return env.state()


# ============ MAIN FUNCTION - REQUIRED FOR OPENENV ============
def main():
    import uvicorn
    print("=" * 50)
    print("🚀 AML Sentinel OpenEnv Server")
    print("=" * 50)
    print("Server running on: http://localhost:7860")
    print("Health check: http://localhost:7860/health")
    print("=" * 50)
    uvicorn.run(app, host="0.0.0.0", port=7860, log_level="info")


if __name__ == "__main__":
    main()