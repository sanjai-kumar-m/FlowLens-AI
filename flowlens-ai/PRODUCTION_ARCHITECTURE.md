# 🏗️ FlowLens AI - Production Multi-Agent Architecture

## 📋 System Overview

FlowLens AI is now a **production-grade, multi-agent intelligent platform** with deterministic reasoning, explainable decisions, and human-in-the-loop control.

---

## 🎯 Architecture Design

### Multi-Agent Pipeline

```
┌─────────────────────────────────────────────────────────────────┐
│                    FlowLens AI Orchestrator                      │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Agent 1: Detection Agent (ML-Based)                            │
│  • Isolation Forest model                                       │
│  • Adaptive thresholds                                          │
│  • Severity classification                                      │
│  Output: DetectionResult                                        │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Agent 2: Explanation Agent (Rule-Based)                        │
│  • Deterministic rule mapping                                   │
│  • Problem identification                                       │
│  • Impact assessment                                            │
│  Output: Explanation                                            │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Agent 3: Root Cause Agent (Logical Inference)                  │
│  • Pattern matching                                             │
│  • Evidence chain construction                                  │
│  • Confidence calculation                                       │
│  Output: RootCause                                              │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Agent 4: Decision Manager (User Workflow)                      │
│  • Telegram interaction                                         │
│  • Permission request                                           │
│  • Response handling                                            │
│  Output: UserDecision                                           │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Agent 5: Fix Agent (Safe Execution)                            │
│  • Action selection                                             │
│  • Safe command execution                                       │
│  • Before/after metrics                                         │
│  Output: FixResult                                              │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Learning Loop (Anomaly Logger)                                 │
│  • Store all cases                                              │
│  • Track user decisions                                         │
│  • Build training dataset                                       │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🤖 Agent Specifications

### 1. Detection Agent
**File:** `agents/detection_agent.py`

**Responsibility:** Detect anomalies using ML models

**Input:** `SystemMetrics`  
**Output:** `DetectionResult`

**Logic:**
1. Query Isolation Forest model for prediction
2. Apply adaptive threshold logic
3. Calculate severity level
4. Return structured result

**Deterministic Rules:**
- Anomaly = Model flags AND (score < -0.12 OR critical usage)
- Critical thresholds: Memory > 92%, Disk > 97%, CPU > 92%
- Severity levels based on fixed metric thresholds

---

### 2. Explanation Agent
**File:** `agents/explanation_agent.py`

**Responsibility:** Map metrics to specific problems with evidence

**Input:** `DetectionResult`  
**Output:** `Explanation`

**Logic:**
1. Analyze each metric against rule table
2. Identify problems above thresholds
3. Collect evidence (actual values)
4. Build problem and impact statements

**Deterministic Rules:**
```python
PROBLEM_RULES = {
    "memory": {
        "critical": {"threshold": 95, "problem": "...", "impact": "..."},
        "high": {"threshold": 90, ...},
        "moderate": {"threshold": 85, ...}
    },
    # ... similar for CPU and disk
}
```

---

### 3. Root Cause Agent
**File:** `agents/root_cause_agent.py`

**Responsibility:** Identify exact root cause using logical inference

**Input:** `{detection, explanation}`  
**Output:** `RootCause`

**Logic:**
1. Match metrics against known cause patterns
2. Score each pattern based on conditions
3. Build evidence chain
4. Calculate confidence

**Known Patterns:**
- Memory Leak (Memory > 90%, CPU < 70%)
- Resource Overload (Memory > 85%, CPU > 80%)
- Disk Space Crisis (Disk > 95%)
- CPU Bottleneck (CPU > 90%, Memory < 80%)
- Normal High Usage (Expected operational range)

---

### 4. Decision Manager
**File:** `agents/decision_manager.py`

**Responsibility:** Handle user approval workflow

**Input:** `AnomalyCase`  
**Output:** `UserDecision`

**Logic:**
1. Format decision request with full context
2. Send to user via Telegram with interactive buttons
3. Wait for response (60s timeout)
4. Process response (PERMIT/IGNORE/STATUS)
5. Return decision

**User Commands:**
- `PERMIT` - Allow system to fix
- `IGNORE` - Skip this anomaly (logged for training)
- `STATUS` - Show detailed analysis

---

### 5. Fix Agent
**File:** `agents/fix_agent.py`

**Responsibility:** Execute safe, controlled system actions

**Input:** `{case, permission}`  
**Output:** `FixResult`

**Logic:**
1. Validate user permission
2. Capture metrics before
3. Select appropriate actions based on metrics
4. Execute actions safely with timeout
5. Capture metrics after
6. Return execution result

**Safe Actions:**
- Kill Chrome processes (Memory > 85%)
- Clear temp files (Disk > 90%)
- Clear recycle bin (Disk > 90%)

---

## 📊 Data Models

**File:** `core/models.py`

All agents communicate through structured dataclasses:

### SystemMetrics
```python
@dataclass
class SystemMetrics:
    cpu: float
    memory: float
    disk: float
    network: float
    timestamp: datetime
```

### DetectionResult
```python
@dataclass
class DetectionResult:
    is_anomaly: bool
    confidence: float
    status: AnomalyStatus
    severity: SeverityLevel
    metrics: SystemMetrics
```

### Explanation
```python
@dataclass
class Explanation:
    problem: str
    impact: str
    affected_resources: List[str]
    evidence: Dict[str, Any]
```

### RootCause
```python
@dataclass
class RootCause:
    cause: str
    reasoning: str
    contributing_factors: List[str]
    confidence: float
    evidence_chain: List[str]
```

### AnomalyCase
```python
@dataclass
class AnomalyCase:
    case_id: str
    timestamp: datetime
    detection: DetectionResult
    explanation: Explanation
    root_cause: RootCause
    proposed_fixes: List[FixAction]
    user_decision: UserDecision
    fix_result: FixResult
```

---

## 🔄 Complete Data Flow

```
1. Collect Metrics
   ↓
2. Detection Agent
   ├─ ML prediction
   ├─ Threshold check
   └─ Severity calculation
   ↓
3. If ANOMALY:
   ├─ Explanation Agent
   │  ├─ Rule-based problem identification
   │  └─ Evidence collection
   ├─ Root Cause Agent
   │  ├─ Pattern matching
   │  ├─ Evidence chain
   │  └─ Confidence calculation
   ├─ Decision Manager
   │  ├─ Send Telegram request
   │  ├─ Wait for response
   │  └─ Return user decision
   ├─ If PERMIT:
   │  └─ Fix Agent
   │     ├─ Select actions
   │     ├─ Execute safely
   │     └─ Capture results
   └─ Log everything
      └─ Anomaly Logger
```

---

## 🔐 Permission System

### Strict Rules:
1. **NO** automatic fixes without permission
2. **ALL** actions require user approval
3. **IGNORE** decisions are logged for learning
4. **TIMEOUT** treated as non-permission

### Workflow:
```
System: "Anomaly detected. Permit fix?"
   ↓
User Options:
   ├─ PERMIT → Execute fix → Log success
   ├─ IGNORE → Skip → Log for training
   ├─ STATUS → Show details → Wait again
   └─ TIMEOUT → Skip → Log event
```

---

## 🧠 Learning Loop

### What Gets Logged:
- System metrics (CPU, Memory, Disk, Network)
- Detection confidence score
- User decision (PERMIT/IGNORE/TIMEOUT)
- Actions taken
- Success/failure status

### How It Improves:
1. **Ignored anomalies** → Potential false positives
2. **Pattern analysis** → Adjust thresholds
3. **User preferences** → Better decision making
4. **Retraining data** → Improved ML model

### Access Learning Data:
```python
from engine.anomaly_logger import anomaly_logger

# Get statistics
stats = anomaly_logger.get_anomaly_statistics()

# Get ignored cases for training
ignored = anomaly_logger.get_ignored_anomalies_for_training()
```

---

## 🚀 Usage

### Start System:
```bash
python run.py
```

### Output Example:
```
======================================================================
🚀 FlowLens AI - Production Multi-Agent System
======================================================================

📋 Architecture:
   Detection Agent → Explanation Agent → Root Cause Agent
   → Decision Manager → Fix Agent

✅ Features:
   • Multi-agent reasoning pipeline
   • Deterministic, explainable decisions
   • User-in-the-loop control
   • Continuous learning from ignored cases
======================================================================

📊 Status: NORMAL | CPU: 15.2% | Memory: 65.3% | Disk: 87.1%
📊 Status: ANOMALY | CPU: 45.8% | Memory: 88.4% | Disk: 92.3%

⚠️  Anomaly detected! Engaging multi-agent pipeline...
🤖 Agent 2/5: Explanation Agent analyzing...
✅ Explanation: 🟠 HIGH: High memory consumption (88.4%)
🤖 Agent 3/5: Root Cause Agent investigating...
✅ Root Cause: Probable memory leak in application(s)
🤖 Agent 4/5: Decision Manager requesting permission...
📱 Action request sent to Telegram
⏳ Waiting for user response...
✅ User Decision: PERMIT
🤖 Agent 5/5: Fix Agent executing...
✅ Fix Status: SUCCESS
   Message: Successfully executed 1 action(s)
✅ Alert cycle completed (User: PERMIT)
```

---

## 📁 Project Structure

```
flowlens-ai/
├── core/                          # Core framework
│   ├── __init__.py
│   ├── models.py                  # Structured data models
│   ├── agent_base.py              # Base agent class
│   └── orchestrator.py            # Main pipeline orchestrator
│
├── agents/                        # Agent implementations
│   ├── __init__.py
│   ├── detection_agent.py         # ML-based detection
│   ├── explanation_agent.py       # Rule-based explanation
│   ├── root_cause_agent.py        # Logical inference
│   ├── fix_agent.py               # Safe execution
│   └── decision_manager.py        # User workflow
│
├── engine/                        # Legacy support
│   ├── anomaly_logger.py          # Learning loop
│   └── ...
│
├── ml/                            # Machine learning
│   ├── predict.py                 # Model inference
│   ├── train.py                   # Model training
│   └── update_model.py            # Model updates
│
├── mobile/                        # Communication
│   └── telegram_agent.py          # Telegram integration
│
├── collector/                     # Data collection
│   └── system_logger.py           # Metrics collector
│
└── run.py                         # Entry point
```

---

## ✅ Production Features

### 1. Deterministic Reasoning
- Same inputs → Same outputs
- No hallucination or guessing
- All decisions based on rules and evidence

### 2. Explainable AI
- Every decision has reasoning
- Evidence chain for root causes
- Clear problem statements

### 3. Human-in-the-Loop
- User must approve all actions
- Interactive Telegram interface
- Timeout protection

### 4. Continuous Learning
- All cases logged
- User decisions tracked
- Data for model improvement

### 5. Error Handling
- Comprehensive exception handling
- Graceful degradation
- Detailed logging

### 6. Modularity
- Each agent is independent
- Easy to extend or replace
- Clear interfaces

---

## 🎯 Key Benefits

| Feature | Benefit |
|---------|---------|
| Multi-Agent Architecture | Separation of concerns, maintainability |
| Deterministic Logic | Predictable, reliable behavior |
| Rule-Based Explanations | No vague AI outputs |
| Root Cause Analysis | Understand WHY, not just WHAT |
| User Permission | Full control, no surprises |
| Learning Loop | System improves over time |
| Structured Data | Easy to analyze and audit |
| Production-Ready | Logging, error handling, monitoring |

---

## 📈 Monitoring & Observability

### Logging:
- All agent actions logged
- Decision rationale recorded
- Errors with full tracebacks

### Metrics:
- Anomaly detection rate
- User response patterns
- Fix success rate
- False positive rate

### Audit Trail:
- Complete case history
- Before/after metrics
- User decisions
- Execution results

---

## 🔮 Future Enhancements

- [ ] Web dashboard for real-time monitoring
- [ ] Automated model retraining pipeline
- [ ] Custom rule engine for users
- [ ] Multi-system support
- [ ] Predictive analytics
- [ ] SLA monitoring
- [ ] Alert escalation policies
- [ ] Integration with external monitoring tools

---

## 📚 References

### Design Patterns:
- **Agent Pattern**: Each agent has single responsibility
- **Pipeline Pattern**: Sequential processing stages
- **Strategy Pattern**: Pluggable agent implementations
- **Observer Pattern**: Event-driven monitoring

### Principles:
- **SOLID**: Each agent follows Single Responsibility
- **Deterministic**: No random outputs
- **Explainable**: All decisions justified
- **Safe**: User permission required

---

**Built for production. Designed for scale. Ready for deployment.** 🚀
