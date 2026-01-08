# Agentic AI Sandbox-as-a-Service (SBaaS)

<p align="center">
  <strong>Safe, Isolated, Deterministic, and Observable Execution of Autonomous AI Agents</strong>
</p>

---

## Overview

SBaaS is a production-grade platform for running autonomous AI agents in controlled sandbox environments. It enables:

- **Autonomous reasoning** with multiple cognitive architectures
- **Safe tool usage** with policy-based access control
- **Long-lived memory** with layered storage and consolidation
- **Multi-agent interaction** in simulated environments
- **Deep observability** with tracing, metrics, and replay

**Sandbox ≠ Production** — This platform is designed for research, testing, policy simulation, and enterprise validation.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Client (SDK / CLI)                        │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│              Control Plane (Auth, Policy, Billing)               │
│  - FastAPI REST API                                              │
│  - JWT/API Key Authentication                                    │
│  - RBAC & Organization Management                                │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Sandbox Orchestrator                          │
│  - Docker/K8s Container Management                               │
│  - Resource Scheduling & Limits                                  │
│  - Health Monitoring                                             │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Sandbox Runtime                             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐              │
│  │ Agent Core  │  │ Environment │  │    Tools    │              │
│  │  - ReAct    │  │  - Banking  │  │  - FS I/O   │              │
│  │  - Planner  │  │  - Health   │  │  - Calc     │              │
│  │  - Graph    │  │  - Support  │  │  - DateTime │              │
│  └─────────────┘  └─────────────┘  └─────────────┘              │
│  ┌─────────────────────────────────────────────────┐            │
│  │              Memory System                       │            │
│  │  Working → Short-Term → Episodic → Long-Term    │            │
│  └─────────────────────────────────────────────────┘            │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                  Observability & Storage                         │
│  - Distributed Tracing    - Metrics Collection                   │
│  - Execution Replay       - Audit Logging                        │
└─────────────────────────────────────────────────────────────────┘
```

---

## Directory Structure

```
agentic-sandbox/
├── control-plane/           # API Gateway & Policy Management
│   ├── api/                 # REST API routes
│   ├── core/                # Config, Security, Auth
│   ├── db/                  # Database models & connections
│   └── services/            # Business logic services
│
├── orchestrator/            # Container Lifecycle Management
│   ├── core/                # Configuration
│   ├── isolation/           # Docker/K8s managers
│   └── monitoring/          # Health checks
│
├── runtime/                 # Agent Execution Environment
│   ├── agents/              # Cognitive architectures
│   │   ├── react_agent.py   # ReAct (Reasoning + Acting)
│   │   ├── planner_agent.py # Plan-and-Execute
│   │   └── graph_agent.py   # State-machine based
│   ├── environments/        # Simulated worlds
│   │   └── templates/       # Banking, Healthcare, Support
│   ├── memory/              # Layered memory system
│   │   └── stores/          # In-memory & Vector stores
│   └── tools/               # Tool system with policies
│
├── sdk/                     # Python Client Library
│   ├── client.py            # Sync client
│   ├── async_client.py      # Async client
│   └── cli.py               # Command-line interface
│
├── observability/           # Monitoring & Debugging
│   ├── tracing.py           # Distributed tracing
│   ├── metrics.py           # Metrics collection
│   └── replay.py            # Execution replay
│
├── infrastructure/          # Deployment Configs
│   ├── kubernetes/          # K8s manifests
│   ├── monitoring/          # Prometheus configs
│   └── security/            # Network policies
│
├── shared/                  # Shared models & utilities
│   ├── models/              # Pydantic models
│   ├── constants/           # Error codes
│   └── utils/               # Exceptions
│
└── tests/                   # Test Suite
    ├── unit/                # Unit tests
    └── integration/         # Integration tests
```

---

## Quick Start

### Prerequisites
- Python 3.10+
- Docker & Docker Compose
- Redis (for caching)

### Installation

```bash
# Clone the repository
git clone <repo-url>
cd agentic-sandbox

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -e ".[dev]"
```

### Running Locally

```bash
# Start infrastructure services
docker-compose -f infrastructure/docker-compose.yml up -d

# Run the Control Plane
cd control-plane
uvicorn app:app --reload --port 8000

# Run the Orchestrator (separate terminal)
cd orchestrator  
uvicorn app:app --reload --port 8001
```

### Using the SDK

```python
from sdk import SBaaSClient

# Initialize client
client = SBaaSClient(
    base_url="http://localhost:8000",
    api_key="your-api-key"
)

# Create a sandbox
sandbox = client.create_sandbox(
    name="fraud-detection-test",
    template_id="banking",
    isolation_level="L2_CONTAINER"
)

# Start the sandbox
client.start_sandbox(sandbox.id)

# Create an agent
agent = client.create_agent(
    name="fraud-analyzer",
    agent_type="react",
    tools=["review_transaction", "flag_suspicious"]
)

# Run the agent
run = client.create_run(
    sandbox_id=sandbox.id,
    agent_id=agent.id,
    initial_goal="Review all pending transactions for fraud indicators"
)
client.start_run(run.id)
```

### Using the CLI

```bash
# Set environment variables
export SBAAS_API_URL=http://localhost:8000
export SBAAS_API_KEY=your-api-key

# List sandboxes
sbaas sandboxes list

# Create a sandbox
sbaas sandboxes create --name "test-sandbox" --template banking

# Create and run an agent
sbaas runs create sbx_xxx --agent agt_xxx --goal "Analyze data" --start --wait
```

---

## Agent Architectures

### ReAct Agent
Implements the Reasoning + Acting paradigm with interleaved thought and action.

```python
from runtime.agents import ReActAgent

agent = ReActAgent(
    agent_id="react-1",
    tools=["search", "calculator"],
    system_prompt="You are a helpful assistant."
)
agent.initialize("Solve the math problem: What is 15% of 250?")
```

### Planner Agent
Creates comprehensive plans upfront and executes step-by-step.

```python
from runtime.agents import PlannerAgent

agent = PlannerAgent(
    agent_id="planner-1",
    tools=["file_read", "file_write"],
    replan_threshold=3  # Replan after 3 consecutive failures
)
```

### Graph Agent
Uses state-machine control flow for complex workflows.

```python
from runtime.agents import GraphAgent, GraphNode, NodeType

agent = GraphAgent(agent_id="graph-1")
agent.add_node(GraphNode(
    id="analyze",
    node_type=NodeType.ACTION,
    handler="analyze_data",
    edges={"success": "report", "failure": "retry"}
))
```

---

## Environment Templates

### Banking Operations
```python
from runtime.environments import BankingEnvironment

env = BankingEnvironment(config={
    "num_customers": 100,
    "fraud_probability": 0.1
})
env.initialize(seed=42)

# Available actions: view_account, transfer_funds, review_transaction,
#                   flag_suspicious, approve_transaction, etc.
```

### Healthcare Diagnostics
```python
from runtime.environments import HealthcareEnvironment

env = HealthcareEnvironment(config={"num_patients": 20})
env.initialize()

# Available actions: view_patient, get_vitals, order_test,
#                   suggest_diagnosis, recommend_treatment, etc.
```

### Customer Support
```python
from runtime.environments import CustomerSupportEnvironment

env = CustomerSupportEnvironment(config={"num_tickets": 50})
env.initialize()

# Available actions: view_ticket, respond_to_customer, escalate_ticket,
#                   search_knowledge_base, resolve_ticket, etc.
```

---

## Memory System

The layered memory architecture supports:

| Layer | Purpose | Volatility |
|-------|---------|------------|
| Working | Current reasoning context | Ephemeral |
| Short-Term | Recent interactions | High |
| Episodic | Event sequences | Medium |
| Long-Term | Consolidated knowledge | Low |
| Meta | Self-model & reflections | Low |

```python
from runtime.memory import MemoryManager, MemoryConfig, MemoryLayer

manager = MemoryManager(config=MemoryConfig(
    working_capacity=10,
    short_term_capacity=50,
    decay_rate=0.1,
    promotion_threshold=0.7
))

# Add memory
await manager.add(
    content="User prefers concise responses",
    layer=MemoryLayer.LONG_TERM,
    salience=0.9
)

# Retrieve relevant memories
memories = await manager.remember("user preferences")
```

---

## Isolation Levels

| Level | Technology | Use Case |
|-------|------------|----------|
| L1 | Python process | Local development |
| L2 | Docker container | Standard isolation |
| L3 | gVisor/Firecracker | Regulated environments |
| L4 | Air-gapped bare metal | Government/high-security |

---

## Running Tests

```bash
# Install test dependencies
pip install -e ".[dev]"

# Run all tests
pytest

# Run with coverage
pytest --cov=runtime --cov=sdk --cov-report=html

# Run specific test file
pytest tests/unit/test_agents.py -v
```

---

## Deployment

### Kubernetes

```bash
# Apply manifests
kubectl apply -f infrastructure/kubernetes/namespace.yaml
kubectl apply -f infrastructure/kubernetes/secrets.yaml
kubectl apply -f infrastructure/kubernetes/control-plane.yaml
kubectl apply -f infrastructure/kubernetes/orchestrator.yaml
kubectl apply -f infrastructure/kubernetes/ingress.yaml
```

### Docker Compose (Development)

```bash
docker-compose -f infrastructure/docker-compose.yml up --build
```

---

## API Reference

### Control Plane Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/sandboxes` | Create sandbox |
| GET | `/api/v1/sandboxes` | List sandboxes |
| POST | `/api/v1/sandboxes/{id}/start` | Start sandbox |
| POST | `/api/v1/sandboxes/{id}/stop` | Stop sandbox |
| POST | `/api/v1/agents` | Create agent |
| POST | `/api/v1/runs/sandboxes/{id}/runs` | Create run |
| POST | `/api/v1/runs/{id}/start` | Start run |
| GET | `/api/v1/runs/{id}/trace` | Get execution trace |

---

## Configuration

### Environment Variables

```bash
# Control Plane
SBAAS_DATABASE_URL=postgresql://user:pass@localhost/sbaas
SBAAS_REDIS_URL=redis://localhost:6379/0
SBAAS_JWT_SECRET=your-secret-key
SBAAS_ORCHESTRATOR_URL=http://orchestrator:8001

# Orchestrator
ORCHESTRATOR_DOCKER_SOCKET=unix:///var/run/docker.sock
ORCHESTRATOR_RUNTIME_IMAGE=sbaas/runtime:latest
```

---

## Design Philosophy

> We optimize for **controllable, observable, auditable autonomy** — not raw autonomy.

This principle ensures:
- ✅ Safety through isolation
- ✅ Trust through observability
- ✅ Enterprise adoption readiness
- ✅ Regulatory compatibility
- ✅ Long-term research viability

---

## Version

**v1.0.0** - Foundational Specification

## License

MIT
