"""
Autonomy Gates & Guarantees
Controls agent autonomy based on environment with strict safety defaults
"""
import logging
from enum import Enum
from typing import Dict, Any, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)

class Environment(Enum):
    DEV = "DEV"
    STAGE = "STAGE" 
    PROD = "PROD"

class AutonomyLevel(Enum):
    FROZEN = "frozen"           # Demo rules only, no decisions
    DECISIONS_ONLY = "decisions_only"  # Decisions allowed, no learning
    FULL_AUTONOMY = "full_autonomy"    # Decisions + learning

@dataclass
class AutonomyConfig:
    """Autonomy configuration per environment"""
    decisions_enabled: bool
    learning_enabled: bool
    explanation_required: bool
    noop_first: bool

class AutonomyGate:
    """
    Environment-based autonomy control with fail-safe defaults
    """
    
    # Strict environment-based autonomy rules
    AUTONOMY_RULES = {
        Environment.DEV: AutonomyConfig(
            decisions_enabled=True,
            learning_enabled=True,
            explanation_required=True,
            noop_first=False
        ),
        Environment.STAGE: AutonomyConfig(
            decisions_enabled=True,
            learning_enabled=False,  # Learning OFF in STAGE
            explanation_required=True,
            noop_first=False
        ),
        Environment.PROD: AutonomyConfig(
            decisions_enabled=False,  # Frozen in PROD
            learning_enabled=False,
            explanation_required=True,
            noop_first=True  # NOOP-first in PROD
        )
    }
    
    def __init__(self):
        self.current_env = None
        self.autonomy_enabled = False
        self._safety_override = False
    
    def configure(self, environment: str, force_enable: bool = False) -> bool:
        """
        Configure autonomy for environment
        Returns: True if configuration successful, False if refused
        """
        try:
            env = Environment(environment.upper())
            self.current_env = env
            
            # Safety check: autonomy must be explicitly enabled
            if not force_enable and not self._is_autonomy_safe(env):
                logger.warning(f"Autonomy refused for {env.value} - safety override required")
                self._fallback_to_demo_safe()
                return False
            
            config = self.AUTONOMY_RULES[env]
            self.autonomy_enabled = config.decisions_enabled
            
            logger.info(f"Autonomy configured for {env.value}: decisions={config.decisions_enabled}, learning={config.learning_enabled}")
            return True
            
        except ValueError:
            logger.error(f"Invalid environment: {environment}")
            self._fallback_to_demo_safe()
            return False
    
    def can_make_decisions(self) -> bool:
        """Check if agent can make autonomous decisions"""
        if not self.current_env:
            return False
        
        config = self.AUTONOMY_RULES[self.current_env]
        return config.decisions_enabled and self.autonomy_enabled
    
    def can_learn(self) -> bool:
        """Check if agent can perform learning updates"""
        if not self.current_env:
            return False
        
        config = self.AUTONOMY_RULES[self.current_env]
        return config.learning_enabled and self.autonomy_enabled
    
    def should_noop_first(self) -> bool:
        """Check if NOOP should be preferred action"""
        if not self.current_env:
            return True  # Safe default
        
        config = self.AUTONOMY_RULES[self.current_env]
        return config.noop_first
    
    def requires_explanation(self) -> bool:
        """Check if decisions require explanations"""
        if not self.current_env:
            return True  # Safe default
        
        config = self.AUTONOMY_RULES[self.current_env]
        return config.explanation_required
    
    def get_autonomy_level(self) -> AutonomyLevel:
        """Get current autonomy level"""
        if not self.autonomy_enabled or not self.current_env:
            return AutonomyLevel.FROZEN
        
        config = self.AUTONOMY_RULES[self.current_env]
        
        if config.learning_enabled:
            return AutonomyLevel.FULL_AUTONOMY
        elif config.decisions_enabled:
            return AutonomyLevel.DECISIONS_ONLY
        else:
            return AutonomyLevel.FROZEN
    
    def emergency_freeze(self, reason: str):
        """Emergency autonomy shutdown"""
        logger.critical(f"EMERGENCY FREEZE: {reason}")
        self.autonomy_enabled = False
        self._safety_override = True
        self._fallback_to_demo_safe()
    
    def _is_autonomy_safe(self, env: Environment) -> bool:
        """Check if autonomy is safe for environment"""
        # Additional safety checks can be added here
        return not self._safety_override
    
    def _fallback_to_demo_safe(self):
        """Fallback to demo-safe behavior"""
        self.current_env = Environment.PROD  # Most restrictive
        self.autonomy_enabled = False
        logger.info("Fallen back to demo-safe behavior")
    
    def get_status(self) -> Dict[str, Any]:
        """Get current autonomy status"""
        return {
            "environment": self.current_env.value if self.current_env else "UNKNOWN",
            "autonomy_level": self.get_autonomy_level().value,
            "can_decide": self.can_make_decisions(),
            "can_learn": self.can_learn(),
            "noop_first": self.should_noop_first(),
            "safety_override": self._safety_override
        }