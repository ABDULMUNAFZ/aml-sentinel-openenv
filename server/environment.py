"""AML Sentinel Environment - OpenEnv compatible"""

from typing import Dict, Any, Tuple, List
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models import Action, Observation, State, Transaction
import random


class AMLSentinelEnv:
    """Anti-Money Laundering compliance environment"""
    
    def __init__(self):
        self.step_count = 0
        self.current_task = "easy"
        self.transactions = []
        self.flagged_ids = []
        self.investigation_log = []
        self.task_completion = 0.0
        self.reward_earned = 0.0
        self.done = False
        self.reset()
    
    def reset(self, task_id: str = "easy") -> Observation:
        """Reset environment to initial state"""
        self.step_count = 0
        self.current_task = task_id
        self.transactions = self._generate_transactions()
        self.flagged_ids = []
        self.investigation_log = []
        self.task_completion = 0.0
        self.reward_earned = 0.0
        self.done = False
        
        return self._get_observation()
    
    def step(self, action: Action) -> Tuple[Observation, float, bool, Dict]:
        """Execute action and return (obs, reward, done, info)"""
        self.step_count += 1
        reward = 0.0
        
        # Process action based on type
        if action.action_type == "flag_transaction":
            tx_id = action.parameters.get("transaction_id")
            if tx_id and tx_id not in self.flagged_ids:
                self.flagged_ids.append(tx_id)
                reward += 0.5  # Good action
                self.task_completion += 0.33
            else:
                reward -= 0.2  # Invalid flag
        
        elif action.action_type == "analyze_entity":
            reward += 0.1  # Small reward for analysis
            self.investigation_log.append(f"Analyzed: {action.parameters}")
        
        elif action.action_type == "done":
            self.done = True
            # Final reward based on task completion
            reward += self.task_completion * 1.0
        
        else:
            reward -= 0.1  # Penalty for invalid action
        
        # Check if task is complete
        if self._check_task_completion():
            self.done = True
            reward += 1.0
        
        self.reward_earned = reward
        
        return self._get_observation(), reward, self.done, {"step": self.step_count}
    
    def state(self) -> State:
        """Return current environment state"""
        return State(
            step_count=self.step_count,
            current_task=self.current_task,
            transactions=self.transactions,
            flagged_ids=self.flagged_ids,
            investigation_log=self.investigation_log,
            task_completion=self.task_completion,
            reward_earned=self.reward_earned,
            done=self.done
        )
    
    def _get_observation(self) -> Observation:
        """Create observation from current state"""
        return Observation(
            current_transactions=self.transactions,
            flagged_transactions=self.flagged_ids,
            investigation_results={
                "task": self.current_task,
                "completion": self.task_completion
            },
            message=f"Task: {self.current_task}. Flag suspicious transactions."
        )
    
    def _generate_transactions(self) -> List[Transaction]:
        """Generate sample transactions"""
        txs = []
        
        # High-value transaction (easy task)
        txs.append(Transaction(
            transaction_id="tx_high_001",
            source_account="ACC_XYZ_CORP",
            destination_account="ACC_ABC_LTD",
            amount=25000.0,
            timestamp="2024-01-15T10:30:00",
            description="High-value transfer"
        ))
        
        # Structuring transactions (medium task)
        for i in range(5):
            txs.append(Transaction(
                transaction_id=f"tx_struct_{i}",
                source_account="ACC_SUSPECT_001",
                destination_account="ACC_SHELL_001",
                amount=9500.0,
                timestamp=f"2024-01-15T14:{i}0:00",
                description=f"Structuring transaction {i}"
            ))
        
        # Periodic/Temporal transactions (harder task)
        # Deposits of $9,900 every Monday for 4 weeks
        for week in range(4):
            day = 15 + (week * 7)
            txs.append(Transaction(
                transaction_id=f"tx_periodic_{week}",
                source_account="ACC_RECURRING_USER",
                destination_account="ACC_OFFSHORE_001",
                amount=9900.0,
                timestamp=f"2024-01-{day}T09:00:00",
                description=f"Weekly recurring transfer week {week}"
            ))

        # Normal transactions
        txs.append(Transaction(
            transaction_id="tx_normal_001",
            source_account="ACC_PERSON_A",
            destination_account="ACC_PERSON_B",
            amount=500.0,
            timestamp="2024-01-15T09:00:00",
            description="Normal payment"
        ))
        
        return txs
    
    def _check_task_completion(self) -> bool:
        """Check if current task is complete"""
        if self.current_task == "easy":
            # Task complete if high-value transaction flagged
            high_value_tx = "tx_high_001"
            return high_value_tx in self.flagged_ids
        
        elif self.current_task == "medium":
            # Task complete if all structuring transactions flagged
            struct_txs = [f"tx_struct_{i}" for i in range(5)]
            return all(tx in self.flagged_ids for tx in struct_txs)
        
        elif self.current_task == "temporal":
            # Task complete if all periodic transactions flagged
            periodic_txs = [f"tx_periodic_{i}" for i in range(4)]
            return all(tx in self.flagged_ids for tx in periodic_txs)
        
        return False