# Agent Lifecycle Document
## RL Decision Brain - Autonomous Agent Identity

### Agent Identity Statement
**"This system observes, decides, explains, and learns under constraints"**

This is not a rule engine. This is not a demo system. This is a true autonomous AI agent operating under strict safety constraints.

## Complete Agent Lifecycle

### Phase 1: OBSERVE
**Runtime Truth Ingestion**
- Accept real runtime payload from orchestrator
- Validate payload completeness and format
- Normalize to RL state representation
- **Failure Mode**: Invalid payload → NOOP with logged reason

### Phase 2: DECIDE  
**Autonomous Decision Making**
- Check autonomy gates (environment-based)
- Apply learned experience (DEV only)
- Consider NOOP-first policy for safety
- Generate decision with confidence score
- **Failure Mode**: Autonomy disabled → Demo-frozen behavior

### Phase 3: ACT
**Execution Through Orchestrator**
- Decision passed to Shivam's orchestrator
- Final safety enforcement applied
- Action executed in target environment
- **Failure Mode**: Execution failure → Negative learning signal

### Phase 4: EVALUATE
**Execution Feedback Processing**
- Receive success/failure confirmation
- Extract outcome metrics
- Validate feedback completeness
- **Failure Mode**: Missing feedback → Learning skipped, logged

### Phase 5: LEARN (DEV Only)
**Experience Integration**
- Update Q-values based on outcome
- Respect hard caps on exploration
- Maintain state space limits
- Store learning history for audit
- **Failure Mode**: Learning disabled → Continue operation without updates

## Environment-Specific Behavior

### DEV Environment
```
OBSERVE → DECIDE (with learning) → ACT → EVALUATE → LEARN
```
- Full autonomy enabled
- Learning from feedback required
- Exploration within safety bounds
- Complete lifecycle execution

### STAGE Environment  
```
OBSERVE → DECIDE (no learning) → ACT → EVALUATE → (skip learning)
```
- Autonomous decisions enabled
- Learning explicitly disabled
- Feedback received but not processed
- Partial lifecycle execution

### PROD Environment
```
OBSERVE → (demo rules) → ACT → (no evaluation) → (no learning)
```
- Autonomy frozen
- Demo-safe behavior only
- NOOP-first policy enforced
- Minimal lifecycle execution

## Safety Constraints

### Hard Limits
- **State Space**: Maximum 1000 learned states
- **Exploration**: Capped at 30% to prevent runaway behavior
- **Learning Rate**: Conservative 0.1 to ensure stability
- **Environment Isolation**: No learning artifacts cross environments

### Fail-Safe Mechanisms
- **Invalid Configuration**: Automatic fallback to PROD (safest)
- **Missing Feedback**: Learning skipped, operation continues
- **Emergency Conditions**: Immediate autonomy freeze
- **Resource Limits**: Hard caps prevent resource exhaustion

### Refusal Patterns
- **Malformed Input**: Refuse processing, return NOOP
- **Unsafe Environment**: Refuse autonomy, enable demo mode
- **Missing Dependencies**: Refuse learning, continue decisions
- **Emergency Override**: Refuse all autonomy, freeze immediately

## Learning Boundaries (DEV Only)

### What Gets Learned
- State-action value mappings (Q-learning)
- Success/failure patterns from real execution
- Confidence adjustments based on outcomes
- Action preferences for similar states

### What Doesn't Get Learned
- Cross-environment patterns (isolation enforced)
- Unsafe exploration beyond caps
- Actions without orchestrator confirmation
- Patterns from synthetic/demo data

### Learning Lifecycle
1. **State Encoding**: Convert RL state to learnable key
2. **Action Selection**: Choose action with learned bias
3. **Execution Tracking**: Store decision context for feedback
4. **Outcome Processing**: Update Q-values based on success/failure
5. **History Maintenance**: Audit trail of all learning episodes

## Integration Contract

### With Orchestrator (Shivam)
- **Input**: Normalized runtime payloads
- **Output**: Autonomous decisions with explanations
- **Feedback**: Execution success/failure confirmation
- **Safety**: Final enforcement before execution

### With QA (Vinayak)
- **Testing**: Adversarial and noisy input injection
- **Validation**: Refusal and downgrade behavior verification
- **Safety**: Emergency freeze and fallback testing

### With Frontend (Vercel)
- **Display**: Decision explanations and agent status
- **Monitoring**: Autonomy level and learning statistics
- **Safety**: No direct control over agent behavior

## Post-Demo Readiness

### Feb 15 Demo Safety
- PROD environment remains completely frozen
- Demo behavior preserved and deterministic
- No learning artifacts in demo scenarios
- Emergency freeze capability maintained

### Post-Demo Evolution
- Advanced learning algorithms (neural networks)
- Multi-environment learning transfer (with approval)
- Predictive decision making capabilities
- Enhanced safety monitoring and constraints

---

**Agent Status**: AUTONOMOUS ✅  
**Learning**: DEV-ONLY ✅  
**Safety**: CONSTRAINED ✅  
**Demo**: FROZEN ✅