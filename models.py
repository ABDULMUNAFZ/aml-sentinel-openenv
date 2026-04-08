"""Pydantic models for AML Sentinel OpenEnv environment"""

from pydantic import BaseModel
from typing import List, Optional, Dict, Any, Literal
from enum import Enum
from datetime import datetime


# ============ Transaction Model ============
class Transaction(BaseModel):
    """Financial transaction to be analyzed"""
    transaction_id: str
    source_account: str
    destination_account: str
    amount: float
    timestamp: str
    is_suspicious: bool = False
    flagged: bool = False
    risk_score: float = 0.0
    description: Optional[str] = None


# ============ Action Models ============
class ActionType(str, Enum):
    QUERY_DB = "query_db"
    ANALYZE_ENTITY = "analyze_entity"
    FLAG_TRANSACTION = "flag_transaction"
    INVESTIGATE_PATH = "investigate_path"
    DONE = "done"


class Action(BaseModel):
    """Agent action in the environment"""
    action_type: ActionType
    parameters: Dict[str, Any] = {}


# ============ Observation Model ============
class Observation(BaseModel):
    """What the agent sees from the environment"""
    current_transactions: List[Transaction]
    flagged_transactions: List[str] = []
    investigation_results: Dict[str, Any] = {}
    message: str = ""
    available_actions: List[str] = [
        "query_db - Search for transactions",
        "analyze_entity - Investigate account or entity",
        "flag_transaction - Mark transaction as suspicious",
        "investigate_path - Trace connections between entities"
    ]


# ============ State Model ============
class State(BaseModel):
    """Complete environment state"""
    step_count: int = 0
    current_task: str = ""
    transactions: List[Transaction] = []
    flagged_ids: List[str] = []
    investigation_log: List[str] = []
    task_completion: float = 0.0
    reward_earned: float = 0.0
    done: bool = False