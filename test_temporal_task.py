import requests
import json
import time

BASE_URL = "http://localhost:7860"

def test_temporal():
    print("--- Starting Temporal Task Test ---")
    
    # 1. Reset to temporal task
    print("\n1. Resetting environment to 'temporal' task...")
    response = requests.post(f"{BASE_URL}/reset", json={"task_id": "temporal"})
    obs = response.json()
    print(f"Initial Message: {obs.get('message')}")
    
    # 2. Get state to see transactions
    print("\n2. Fetching current transactions...")
    response = requests.get(f"{BASE_URL}/state")
    state = response.json()
    transactions = state.get('transactions', [])
    
    # Find the periodic ones
    periodic_ids = [tx['transaction_id'] for tx in transactions if 'tx_periodic' in tx['transaction_id']]
    print(f"Found periodic transactions: {periodic_ids}")
    
    # 3. Flag them one by one
    print("\n3. Flagging the periodic transactions...")
    for tx_id in periodic_ids:
        action = {
            "action_type": "flag_transaction",
            "parameters": {"transaction_id": tx_id}
        }
        response = requests.post(f"{BASE_URL}/step", json=action)
        res = response.json()
        reward = res.get('reward')
        done = res.get('done')
        print(f"Flagged {tx_id} -> Reward: {reward}, Done: {done}")
        
    # 4. Final state check
    print("\n4. Final State Check...")
    response = requests.get(f"{BASE_URL}/state")
    final_state = response.json()
    print(f"Task: {final_state.get('current_task')}")
    print(f"Completion: {final_state.get('task_completion')}")
    print(f"Done: {final_state.get('done')}")
    
    if final_state.get('done'):
        print("\nSUCCESS: Temporal task completed successfully!")
    else:
        print("\nFAILURE: Task not completed.")

if __name__ == "__main__":
    try:
        test_temporal()
    except Exception as e:
        print(f"Error: {e}")
