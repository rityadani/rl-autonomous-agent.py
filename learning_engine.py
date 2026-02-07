"""
Learning Engine - DEV Only with Safety Constraints
Real RL learning with hard caps and feedback requirements
"""
import logging
from typing import Dict, Any, Optional
from dataclasses import dataclass
import json

logger = logging.getLogger(__name__)

@dataclass
class LearningState:
    """State-action pair for learning"""
    state_hash: str
    action: str
    reward: float
    timestamp: float

class SafeLearningEngine:
    """DEV-only learning with hard safety constraints"""
    
    MAX_STATES = 1000  # Hard cap on state space
    MAX_EXPLORATION = 0.3  # Exploration limit
    LEARNING_RATE = 0.1
    
    def __init__(self):
        self.q_table = {}  # Simple Q-learning table
        self.state_count = 0
        self.learning_history = []
        self.enabled = False
    
    def enable_learning(self, environment: str):
        """Enable learning only for DEV"""
        if environment == "DEV":
            self.enabled = True
            logger.info("Learning ENABLED for DEV environment")
        else:
            self.enabled = False
            logger.info(f"Learning DISABLED for {environment} environment")
    
    def learn_from_feedback(self, state_key: str, action: str, success: bool, outcome_data: Dict[str, Any]):
        """Learn from execution feedback - DEV only"""
        if not self.enabled:
            logger.info("Learning disabled - feedback skipped")
            return
        
        # Hard cap on state space growth
        if state_key not in self.q_table and self.state_count >= self.MAX_STATES:
            logger.warning(f"State space limit reached ({self.MAX_STATES}) - learning capped")
            return
        
        # Initialize state if new
        if state_key not in self.q_table:
            self.q_table[state_key] = {"noop": 0.0, "scale_up": 0.0, "scale_down": 0.0, "restart": 0.0}
            self.state_count += 1
        
        # Calculate reward
        reward = 1.0 if success else -0.5
        
        # Simple Q-learning update
        current_q = self.q_table[state_key].get(action, 0.0)
        self.q_table[state_key][action] = current_q + self.LEARNING_RATE * (reward - current_q)
        
        # Store learning history
        self.learning_history.append({
            "state": state_key,
            "action": action,
            "reward": reward,
            "success": success
        })
        
        logger.info(f"Learning update: {action} -> reward={reward}, new_q={self.q_table[state_key][action]:.3f}")
    
    def get_action_values(self, state_key: str) -> Dict[str, float]:
        """Get Q-values for state"""
        if not self.enabled or state_key not in self.q_table:
            return {"noop": 0.0, "scale_up": 0.0, "scale_down": 0.0, "restart": 0.0}
        return self.q_table[state_key].copy()
    
    def get_learning_stats(self) -> Dict[str, Any]:
        """Get learning statistics"""
        return {
            "enabled": self.enabled,
            "states_learned": self.state_count,
            "max_states": self.MAX_STATES,
            "learning_episodes": len(self.learning_history),
            "exploration_cap": self.MAX_EXPLORATION
        }