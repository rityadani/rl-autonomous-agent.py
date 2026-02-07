# RL Decision Brain - Autonomous Agent (Guarded Autonomy Phase-1)

## Overview

This is the controlled transition from demo-frozen intelligence to real autonomous behavior. The RL Decision Brain operates as a true autonomous AI agent under strict safety cages, while demo mode remains fully frozen.

**Agent Identity**: This system observes, decides, explains, and learns under constraints.

## Runtime Truth Contract (Post-Demo)

### Expected Payload Structure
The agent accepts normalized runtime payloads from Shivam's orchestrator:

```json
{
  "app": "string",           // Application identifier
  "env": "DEV|STAGE|PROD",   // Environment
  "state": "string",         // Current application state
  "latency_ms": "float",     // Response latency in milliseconds
  "errors_last_min": "int",  // Error count in last minute
  "workers": "int"           // Current worker count
}
```

### Validation & Safety
- **Incomplete payload**: Immediate NOOP with logged reason
- **Malformed data**: Automatic fallback to NOOP-safe state
- **Missing fields**: System refuses and defaults to demo-safe behavior

### State Normalization
Runtime truth is converted to normalized RL state:
- `health_score`: 0.0-1.0 (inverse of latency + errors)
- `load_factor`: 0.0-1.0 (based on latency)
- `error_rate`: 0.0-1.0 (normalized error count)
- `worker_utilization`: 0.0-1.0 (normalized worker count)

## Autonomy Gates & Guarantees

### Environment-Based Control

| Environment | Decisions | Learning | Behavior |
|-------------|-----------|----------|----------|
| **DEV**     | ✅ Enabled | ✅ Enabled | Full autonomy with learning |
| **STAGE**   | ✅ Enabled | ❌ Disabled | Decisions only, no learning |
| **PROD**    | ❌ Frozen  | ❌ Disabled | Demo rules, NOOP-first |

### Safety Guarantees
- **Opt-in autonomy**: Must be explicitly enabled per environment
- **Fail-safe defaults**: Invalid configuration → demo-safe behavior
- **Emergency freeze**: Immediate shutdown capability with reason logging
- **NOOP-first policy**: Prefer no action when system is healthy

### Autonomy Levels
1. **FROZEN**: Demo rules only, no autonomous decisions
2. **DECISIONS_ONLY**: Autonomous decisions allowed, learning disabled
3. **FULL_AUTONOMY**: Decisions + learning enabled (DEV only)

## Learning Boundaries & Why They're Safe

### DEV-Only Learning
- Learning is **strictly limited** to DEV environment
- Requires explicit execution feedback from orchestrator
- Skipped if feedback is missing (logged for audit)
- **Hard caps prevent runaway behavior**

### Learning Constraints
- **State space limit**: Maximum 1000 learned states
- **Exploration cap**: 30% maximum to prevent unsafe exploration
- **Learning rate**: Conservative 0.1 for stability
- **No learning artifacts** propagated to STAGE or PROD

### Learning Lifecycle (DEV Only)
1. **Observe**: Normalize runtime state
2. **Decide**: Make autonomous decision with learned bias
3. **Act**: Execute through orchestrator
4. **Evaluate**: Receive execution feedback (required)
5. **Learn**: Update Q-values based on success/failure

### Safety Mechanisms
- **Feedback requirement**: Learning only occurs with orchestrator confirmation
- **Hard resource limits**: Prevent memory/compute exhaustion
- **Environment isolation**: No cross-environment learning transfer
- **Audit trail**: Complete history of learning episodes

## Agent Lifecycle

The complete agent lifecycle follows this pattern:

```
Runtime Payload → Validate → Normalize → Check Autonomy → Decide → Explain → Log
                     ↓
                 Invalid? → NOOP (logged reason)
                     ↓
                 Valid → Autonomous Decision (if allowed)
                     ↓
                 Execution Feedback → Learning Update (DEV only)
```

## Integration Points

### Shivam Pal - Orchestrator
- **Input**: Supplies normalized real runtime payloads
- **Output**: Executes actions after final safety enforcement
- **Contract**: Must provide execution feedback for learning

### Vinayak - QA
- **Testing**: Injects noisy, partial, and adversarial runtime signals
- **Validation**: Confirms refusal, downgrade, and NOOP behavior
- **Safety**: Validates emergency freeze and fallback mechanisms

### Frontend (Vercel) - Demo UI
- **Consumption**: Decision + explanation output only
- **Display**: Agent status and autonomy level
- **Safety**: No direct control over agent behavior

## Safety Features

### Refusal Mechanisms
- Invalid environment configuration → Refuse and log
- Malformed runtime payload → NOOP with reason
- Missing orchestrator feedback → Skip learning, continue operation

### Downgrade Paths
- Autonomy misconfiguration → Fallback to demo-safe behavior
- Emergency conditions → Immediate freeze with reason logging
- Learning failures → Continue decisions, disable learning

### NOOP Intelligence
- **NOOP is a valid intelligent decision**
- Preferred when system health is good
- Always available as safe fallback
- Includes explanatory reasoning

## Environment Configuration

### DEV Environment
```python
agent.configure_environment("DEV")
# Enables: Decisions + Learning + Explanations
```

### STAGE Environment
```python
agent.configure_environment("STAGE")
# Enables: Decisions + Explanations (Learning OFF)
```

### PROD Environment
```python
agent.configure_environment("PROD")
# Enables: Demo behavior only (Frozen, NOOP-first)
```

## Emergency Procedures

### Emergency Freeze
```python
agent.emergency_shutdown("Security incident detected")
# Immediately disables all autonomy, falls back to demo-safe
```

### Status Monitoring
```python
status = agent._get_status()
# Returns: autonomy level, decision count, learning status
```

## Post-Demo Roadmap

### Phase 2 (Post Feb 15)
- Advanced learning algorithms
- Multi-environment learning transfer
- Enhanced decision confidence modeling
- Real-time safety monitoring

### Phase 3 (Future)
- Cross-application learning
- Predictive decision making
- Advanced safety constraints
- Full production autonomy (with approval)

---

**Critical Safety Note**: This system is designed to refuse unsafe operations and default to NOOP behavior. Autonomy is opt-in, environment-gated, and can be immediately frozen for safety.