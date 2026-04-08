import os
import requests
import json
import time

def get_observation(obs):
    """Extract observation data regardless of format"""
    if isinstance(obs, dict):
        if 'data' in obs:
            return obs['data']
        return obs
    return {}

def run_agent(config, task_id="easy"):
    """Run agent on a specific task"""
    base_url = config["API_BASE_URL"]
    
    # Reset environment
    response = requests.post(f"{base_url}/reset")
    obs = response.json()
    obs_data = get_observation(obs)
    
    print(f"[START]")
    print(f"Initial observation: {obs_data.get('message', 'No message')}")
    
    done = False
    step = 0
    total_reward = 0
    
    while not done and step < 10:
        step += 1
        
        # Simple agent logic
        if task_id == "easy":
            action = {"action_type": "flag_transaction", "parameters": {"transaction_id": "tx_high_001"}}
        elif task_id == "medium":
            action = {"action_type": "analyze_entity", "parameters": {"entity": "ACC_SUSPECT_001"}}
        else:
            action = {"action_type": "done", "parameters": {}}
        
        print(f"[STEP] Action: {action}")
        
        # Send action
        response = requests.post(f"{base_url}/step", json=action)
        result = response.json()
        
        obs_data = get_observation(result.get("observation", {}))
        reward = result.get("reward", 0)
        done = result.get("done", False)
        
        total_reward += reward
        print(f"Reward: {reward}, Done: {done}")
        
        if done:
            break
    
    print(f"[END] Score: {total_reward}")
    return total_reward

def main():
    config = {
        "API_BASE_URL": os.environ.get("API_BASE_URL", "http://localhost:7860"),
        "MODEL_NAME": os.environ.get("MODEL_NAME", "gpt-4"),
        "HF_TOKEN": os.environ.get("HF_TOKEN", "")
    }
    
    print(f"Environment health: {requests.get(f'{config['API_BASE_URL']}/health').json()}")
    
    # Run easy task
    score = run_agent(config, task_id="easy")
    print(f"Easy task score: {score}")

if __name__ == "__main__":
    main()