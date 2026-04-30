"""FastAPI server for AML Sentinel OpenEnv environment"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Any
import sys
import os

# Add server and parent directories to path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, current_dir)
sys.path.insert(0, parent_dir)

from environment import AMLSentinelEnv
from models import Action, Observation, State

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
async def reset_environment(params: Dict[str, Any] = None) -> Observation:
    global env
    env = AMLSentinelEnv()
    task_id = "easy"
    if params and "task_id" in params:
        task_id = params["task_id"]
    obs = env.reset(task_id=task_id)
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


def main():
    import uvicorn
    print("=" * 50)
    print("AML Sentinel OpenEnv Server")
    print("=" * 50)
    print("Server running on: http://localhost:7860")
    print("Health check: http://localhost:7860/health")
    print("=" * 50)
    uvicorn.run(app, host="0.0.0.0", port=7860, log_level="info")


if __name__ == "__main__":
    main()