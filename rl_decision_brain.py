"""
RL Decision Brain - Autonomous Agent with Guarded Autonomy
Post-Demo Phase: Real autonomous behavior under strict safety cages
"""
import logging
from typing import Dict, Any, Tuple, Optional
from dataclasses import dataclass
from enum import Enum

from runtime_state_normalizer import RuntimeStateNormalizer, RLState
from autonomy_gate import AutonomyGate, AutonomyLevel
from learning_engine import SafeLearningEngine

logger = logging.getLogger(__name__)

class ActionType(Enum):
    NOOP = "noop"
    SCALE_UP = "scale_up"
    SCALE_DOWN = "scale_down"
    RESTART = "restart"
    ALERT = "alert"

@dataclass
class Decision:
    """Agent decision with explanation"""
    action: ActionType
    confidence: float
    explanation: str
    requires_confirmation: bool

class RLDecisionBrain:
    """
    Autonomous RL Agent with Runtime Truth and Guarded Autonomy
    
    This system observes, decides, explains, and learns under constraints
    """
    
    def __init__(self):
        self.normalizer = RuntimeStateNormalizer()
        self.autonomy_gate = AutonomyGate()
        self.learning_engine = SafeLearningEngine()
        self.decision_count = 0
        self.learning_enabled = False
        self.pending_decisions = {}  # Track decisions awaiting feedback
        
        logger.info("RL Decision Brain initialized - Autonomous Agent Identity Confirmed")
        logger.info("Agent Identity: This system observes, decides, explains, and learns under constraints")
    
    def configure_environment(self, environment: str) -> bool:
        """Configure agent for specific environment"""
        success = self.autonomy_gate.configure(environment, force_enable=True)
        self.learning_enabled = self.autonomy_gate.can_learn()
        
        # Enable learning engine for DEV only
        self.learning_engine.enable_learning(environment)
        
        logger.info(f"Environment configured: {environment}, Learning: {self.learning_enabled}")
        return success
    
    def process_runtime_payload(self, payload: Dict[str, Any]) -> Tuple[Decision, Dict[str, Any]]:
        """
        Main agent lifecycle: observe → decide → explain
        
        Args:
            payload: Runtime payload from orchestrator
            
        Returns:
            (decision, status_info)
        """
        self.decision_count += 1
        
        # OBSERVE: Normalize runtime truth
        rl_state, is_valid = self.normalizer.normalize(payload)
        
        if not is_valid:
            return self._noop_decision("Invalid runtime payload"), self._get_status()
        
        # DECIDE: Make autonomous decision (if allowed)
        if self.autonomy_gate.can_make_decisions():
            decision = self._make_autonomous_decision(rl_state)
        else:
            decision = self._demo_frozen_decision(rl_state)
        
        # Log decision for learning feedback
        self._log_decision(rl_state, decision)
        
        return decision, self._get_status()
    
    def provide_execution_feedback(self, decision_id: str, success: bool, outcome_data: Dict[str, Any]):
        """
        Provide execution feedback for learning (DEV only)
        Required for learning - skipped if missing
        """
        if not self.learning_enabled:
            logger.info("Learning disabled - feedback ignored")
            return
        
        if decision_id not in self.pending_decisions:
            logger.warning(f"No pending decision found for ID: {decision_id}")
            return
        
        # Get decision context
        decision_context = self.pending_decisions[decision_id]
        state_key = decision_context['state_key']
        action = decision_context['action']
        
        # Learn from feedback
        self.learning_engine.learn_from_feedback(state_key, action, success, outcome_data)
        
        # Clean up
        del self.pending_decisions[decision_id]
        
        logger.info(f"Learning feedback processed for decision {decision_id}: success={success}")
    
    def _make_autonomous_decision(self, state: RLState) -> Decision:
        """Make autonomous decision based on RL state and learned experience"""
        
        # Create state key for learning
        state_key = f"h{state.health_score:.1f}_l{state.load_factor:.1f}_e{state.error_rate:.1f}"
        
        # NOOP-first policy for safety
        if self.autonomy_gate.should_noop_first():
            if state.health_score > 0.7:  # System is healthy
                return self._create_decision(ActionType.NOOP, "System healthy - no action needed", state_key, 1.0)
        
        # Get learned action values if available
        action_values = self.learning_engine.get_action_values(state_key)
        
        # Decision logic with learning influence
        if state.error_rate > 0.8:
            action = ActionType.RESTART
            confidence = 0.9 + (action_values.get("restart", 0.0) * 0.1)
            explanation = f"High error rate ({state.error_rate:.2f}) - learned confidence: {action_values.get('restart', 0.0):.2f}"
            return self._create_decision(action, explanation, state_key, confidence, True)
        
        if state.load_factor > 0.8 and state.worker_utilization < 0.5:
            action = ActionType.SCALE_UP
            confidence = 0.7 + (action_values.get("scale_up", 0.0) * 0.1)
            explanation = f"High load ({state.load_factor:.2f}) - learned confidence: {action_values.get('scale_up', 0.0):.2f}"
            return self._create_decision(action, explanation, state_key, confidence)
        
        if state.load_factor < 0.2 and state.worker_utilization > 0.8:
            action = ActionType.SCALE_DOWN
            confidence = 0.6 + (action_values.get("scale_down", 0.0) * 0.1)
            explanation = f"Low load ({state.load_factor:.2f}) - learned confidence: {action_values.get('scale_down', 0.0):.2f}"
            return self._create_decision(action, explanation, state_key, confidence)
        
        return self._create_decision(ActionType.NOOP, "No clear action needed based on current state", state_key, 1.0)
    
    def _demo_frozen_decision(self, state: RLState) -> Decision:
        """Demo-frozen behavior (PROD mode)"""
        return Decision(
            action=ActionType.NOOP,
            confidence=1.0,
            explanation="Demo mode - autonomous decisions disabled",
            requires_confirmation=False
        )
    
    def _noop_decision(self, reason: str) -> Decision:
        """Create NOOP decision with explanation"""
        return Decision(
            action=ActionType.NOOP,
            confidence=1.0,
            explanation=reason,
            requires_confirmation=False
        )
    
    def _create_decision(self, action: ActionType, explanation: str, state_key: str, confidence: float, requires_confirmation: bool = False) -> Decision:
        """Create decision and track for learning feedback"""
        decision = Decision(
            action=action,
            confidence=min(confidence, 1.0),  # Cap at 1.0
            explanation=explanation,
            requires_confirmation=requires_confirmation
        )
        
        # Track decision for learning feedback
        if self.learning_enabled:
            decision_id = f"decision_{self.decision_count}"
            self.pending_decisions[decision_id] = {
                'state_key': state_key,
                'action': action.value,
                'timestamp': self.decision_count
            }
        
        return decision
    
    def _log_decision(self, state: RLState, decision: Decision):
        """Log decision for potential learning feedback"""
        logger.info(f"Decision #{self.decision_count}: {decision.action.value} "
                   f"(confidence: {decision.confidence:.2f}) - {decision.explanation}")
    
    def _get_status(self) -> Dict[str, Any]:
        """Get current agent status"""
        return {
            "decision_count": self.decision_count,
            "autonomy_status": self.autonomy_gate.get_status(),
            "learning_stats": self.learning_engine.get_learning_stats(),
            "pending_decisions": len(self.pending_decisions),
            "agent_identity": "This system observes, decides, explains, and learns under constraints"
        }
    
    def emergency_shutdown(self, reason: str):
        """Emergency shutdown of autonomous behavior"""
        self.autonomy_gate.emergency_freeze(reason)
        self.learning_enabled = False
        logger.critical(f"Agent emergency shutdown: {reason}")

# Example usage and testing
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Initialize agent
    agent = RLDecisionBrain()
    
    # Test DEV environment
    agent.configure_environment("DEV")
    
    # Test runtime payload
    test_payload = {
        "app": "web-service",
        "env": "DEV",
        "state": "running",
        "latency_ms": 150.0,
        "errors_last_min": 2,
        "workers": 5
    }
    
    decision, status = agent.process_runtime_payload(test_payload)
    print(f"Decision: {decision.action.value} - {decision.explanation}")
    print(f"Status: {status}")