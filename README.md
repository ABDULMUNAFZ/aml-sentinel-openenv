# AML-Sentinel 🛡️

**AI Compliance Agent for Anti-Money Laundering (AML)**

A production-ready OpenEnv environment for training and evaluating AI agents on real-world financial transaction monitoring tasks.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.11-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115.0-green.svg)

---

## 🎯 Overview

AML-Sentinel simulates a financial compliance monitoring system where AI agents must detect suspicious transactions, identify structuring patterns, and trace connections through shell company networks to find Politically Exposed Persons (PEPs).

### Key Features

- ✅ **3 Progressive Tasks**: Easy → Medium → Hard difficulty levels
- ✅ **Dense Reward Function**: Partial credit for intermediate progress
- ✅ **Realistic Scenarios**: Based on real AML compliance workflows
- ✅ **OpenEnv Compatible**: Follows OpenEnv specification
- ✅ **Production Ready**: Dockerized, tested, and deployable to HuggingFace Spaces

---

## 🎮 Tasks

### Easy: High-Value Transaction Detection
**Goal**: Find and flag any single transaction with amount > $10,000

**Grading**: Binary (0.0 or 1.0)
- Returns 1.0 if the high-value transaction is correctly flagged
- Returns 0.0 otherwise

### Medium: Structuring Pattern Detection
**Goal**: Detect "structuring" - multiple transactions just under $10k threshold to the same destination within 1 hour

**Grading**: Proportional (0.0 to 1.0)
- Returns percentage of structuring transactions correctly identified
- Example: 4 out of 5 correct = 0.8 score

### Hard: Shell Company to PEP Tracing
**Goal**: Trace the ownership graph from a shell company to find a connection to a Politically Exposed Person (PEP)

**Grading**: Binary (0.0 or 1.0)
- Returns 1.0 if a valid path to PEP is found
- Returns 0.0 otherwise

---

## 🎁 Reward Function

Dense reward system with partial credit:

| Action | Reward | Description |
|--------|--------|-------------|
| Valid action | +0.1 | Any successful query, analysis, flag, or trace |
| Invalid action | -0.2 | Malformed action or missing parameters |
| High-value detection | +0.5 | Correctly flag transaction > $10k |
| Structuring link | +0.3 | Each correctly linked structuring transaction |
| PEP connection | +1.0 | Successfully trace path to PEP |

---

## 🚀 Quick Start

### Local Development

```bash
# Clone the repository
cd AML-Sentinel

# Install dependencies
pip install -r requirements.txt

# Start the server
python -m server.app

# Server runs on http://localhost:7860
```

### Test the Environment

```bash
# In a new terminal, run the inference script
export OPENAI_API_KEY="your-key-here"
export API_BASE_URL="http://localhost:7860"
export MODEL_NAME="gpt-4"

python inference.py easy
```

### Docker Deployment

```bash
# Build the image
docker build -t aml-sentinel .

# Run the container
docker run -p 7860:7860 aml-sentinel

# Access at http://localhost:7860
```

---

## 📡 API Endpoints

### POST `/reset`
Reset the environment to initial state.

**Request**:
```json
{
  "task_id": "easy",  // Optional: "easy", "medium", "hard"
  "seed": 42          // Optional: random seed
}
```

**Response**:
```json
{
  "message": "AML monitoring system initialized. Task: easy",
  "data": {
    "task": "easy",
    "task_description": "Find and flag any transaction with amount greater than $10,000",
    "available_actions": ["query_db", "analyze_entity", "flag_transaction", "trace_connections"],
    "database_tables": ["transactions", "entities", "relationships"]
  },
  "success": true
}
```

### POST `/step`
Execute an action in the environment.

**Request**:
```json
{
  "action": {
    "action_type": "query_db",
    "parameters": {
      "table": "transactions",
      "filters": {"min_amount": 10000}
    }
  }
}
```

**Response**:
```json
{
  "observation": {
    "message": "Query returned 1 transactions",
    "data": {
      "results": [
        {
          "txn_id": "TXN007",
          "amount": 25000.0,
          "from_entity": "ACCT125",
          "to_entity": "ACCT350",
          "timestamp": "2026-04-07T16:59:25.123456",
          "flagged": false
        }
      ]
    },
    "success": true
  },
  "reward": 0.1,
  "done": false,
  "info": {"step": 1}
}
```

### GET `/state`
Get current environment state.

**Response**:
```json
{
  "task": "easy",
  "episode_step": 2,
  "total_reward": 0.6,
  "done": false,
  "flagged_transactions": ["TXN007"],
  "queries_made": [...],
  "connections_found": []
}
```

---

## 🎯 Available Actions

### 1. query_db
Query database tables (transactions, entities, relationships)

```json
{
  "action_type": "query_db",
  "parameters": {
    "table": "transactions",
    "filters": {
      "min_amount": 10000,
      "from_entity": "ACCT125"
    }
  }
}
```

**Filters**:
- `min_amount`, `max_amount`: Filter by transaction amount
- `from_entity`, `to_entity`: Filter by source/destination
- `type`: Filter entities by type (person, company)
- `pep_status`: Filter entities by PEP status (true/false)

### 2. analyze_entity
Analyze a specific entity and its connections

```json
{
  "action_type": "analyze_entity",
  "parameters": {
    "entity_id": "SHELL_A"
  }
}
```

### 3. flag_transaction
Flag a suspicious transaction

```json
{
  "action_type": "flag_transaction",
  "parameters": {
    "txn_id": "TXN007",
    "reason": "high_value"
  }
}
```

### 4. trace_connections
Trace connections between entities through ownership graph

```json
{
  "action_type": "trace_connections",
  "parameters": {
    "from_entity": "SHELL_A",
    "to_entity": "ENTITY_PEP_ALPHA"
  }
}
```

---

## 🧪 Validation

The environment passes OpenEnv validation requirements:

```bash
# Install openenv CLI (if available)
pip install openenv

# Validate the environment
openenv validate .
```

**Validation checks**:
- ✅ Required endpoints (`/reset`, `/step`, `/state`)
- ✅ Pydantic v2 models with type hints
- ✅ Correct response formats
- ✅ Docker container builds and runs
- ✅ Port 7860 exposed
- ✅ Health check endpoint

---

## 📊 Example Agent Flow

```python
# 1. Reset environment
observation = env.reset(task_id="easy")

# 2. Query for high-value transactions
action = {
    "action_type": "query_db",
    "parameters": {
        "table": "transactions",
        "filters": {"min_amount": 10000}
    }
}
obs, reward, done, info = env.step(action)

# 3. Flag suspicious transaction
action = {
    "action_type": "flag_transaction",
    "parameters": {
        "txn_id": "TXN007",
        "reason": "high_value"
    }
}
obs, reward, done, info = env.step(action)

# 4. Check grader score
if done:
    print(f"Grader score: {info['grader_score']}")  # 1.0 if correct
```

---

## 🏗️ Architecture

```
AML-Sentinel/
├── server/
│   ├── app.py              # FastAPI server with endpoints
│   └── environment.py      # Core environment logic
├── models.py               # Pydantic v2 models
├── inference.py            # OpenAI client script
├── Dockerfile              # Container configuration
├── openenv.yaml            # Environment metadata
├── requirements.txt        # Python dependencies
└── README.md              # Documentation
```

---

## 🔧 Configuration

### Environment Variables

```bash
# API Configuration
export API_BASE_URL="http://localhost:7860"
export MODEL_NAME="gpt-4"
export OPENAI_API_KEY="your-key-here"
export HF_TOKEN="your-hf-token"  # For HuggingFace Spaces
```

### Customization

**Adjust max steps**:
```python
# In server/environment.py
self.max_steps = 30  # Default: 20
```

**Modify reward values**:
```python
# In server/environment.py _execute_action() methods
reward += 0.5  # Adjust as needed
```

---

## 📈 Performance Metrics

| Metric | Value |
|--------|-------|
| API Response Time | < 100ms |
| Docker Image Size | ~500MB |
| Memory Usage | ~200MB |
| Startup Time | ~3s |

---

## 🤝 Contributing

Contributions welcome! Areas for enhancement:

- [ ] Add more sophisticated structuring patterns
- [ ] Implement graph visualization for shell companies
- [ ] Add time-series analysis for transaction patterns
- [ ] Support for multi-agent scenarios
- [ ] Enhanced grading with partial path credit

---

## 📝 License

MIT License - see LICENSE file for details

---

## 🏆 Hackathon Tips

1. **Start with Easy Task**: Validate your agent logic works
2. **Use Dense Rewards**: The environment provides feedback at each step
3. **Query Strategically**: Minimize unnecessary database queries
4. **Graph Algorithms**: BFS/DFS are effective for PEP tracing
5. **Pattern Recognition**: Look for temporal and amount patterns in medium task

---

## 📞 Support

- **Issues**: Open a GitHub issue
- **Documentation**: See `openenv.yaml` for detailed specs
- **API Docs**: Visit `http://localhost:7860/docs` when running

---

## 🎯 Success Metrics

Your agent should aim for:

- **Easy Task**: 100% accuracy (1.0 grader score)
- **Medium Task**: ≥80% detection rate (≥0.8 grader score)
- **Hard Task**: 100% path discovery (1.0 grader score)
- **Efficiency**: Complete tasks in <15 steps on average

---

**Built with ❤️ for the OpenEnv Hackathon**

Happy coding! 🚀
