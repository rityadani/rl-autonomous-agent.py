"""
Runtime State Normalizer - Post-Demo Phase
Converts real runtime payloads to RL state representation
"""
import logging
from typing import Dict, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class RuntimeValidationError(Exception):
    """Raised when runtime payload is incomplete or malformed"""
    pass

@dataclass
class RuntimePayload:
    """Expected runtime payload structure from orchestrator"""
    app: str
    env: str
    state: str
    latency_ms: float
    errors_last_min: int
    workers: int

@dataclass
class RLState:
    """Normalized RL state representation"""
    app_hash: int
    env_level: int  # 0=DEV, 1=STAGE, 2=PROD
    health_score: float  # 0.0-1.0
    load_factor: float   # 0.0-1.0
    error_rate: float    # 0.0-1.0
    worker_utilization: float  # 0.0-1.0

class RuntimeStateNormalizer:
    """Converts runtime truth to RL state"""
    
    ENV_MAPPING = {"DEV": 0, "STAGE": 1, "PROD": 2}
    MAX_LATENCY = 5000.0  # ms
    MAX_ERRORS = 100
    MAX_WORKERS = 50
    
    def __init__(self):
        self.validation_enabled = True
    
    def normalize(self, payload: Dict[str, Any]) -> Tuple[RLState, bool]:
        """
        Convert runtime payload to RL state
        Returns: (rl_state, is_valid)
        If invalid, returns NOOP-safe state
        """
        try:
            runtime = self._validate_payload(payload)
            rl_state = self._convert_to_rl_state(runtime)
            logger.info(f"Runtime normalized: {runtime.app}@{runtime.env}")
            return rl_state, True
            
        except RuntimeValidationError as e:
            logger.error(f"Runtime validation failed: {e}")
            return self._noop_safe_state(), False
    
    def _validate_payload(self, payload: Dict[str, Any]) -> RuntimePayload:
        """Strict validation of runtime payload"""
        required_fields = ['app', 'env', 'state', 'latency_ms', 'errors_last_min', 'workers']
        
        for field in required_fields:
            if field not in payload:
                raise RuntimeValidationError(f"Missing required field: {field}")
        
        try:
            return RuntimePayload(
                app=str(payload['app']),
                env=str(payload['env']).upper(),
                state=str(payload['state']),
                latency_ms=float(payload['latency_ms']),
                errors_last_min=int(payload['errors_last_min']),
                workers=int(payload['workers'])
            )
        except (ValueError, TypeError) as e:
            raise RuntimeValidationError(f"Invalid payload format: {e}")
    
    def _convert_to_rl_state(self, runtime: RuntimePayload) -> RLState:
        """Convert validated runtime to normalized RL state"""
        
        # Environment level
        env_level = self.ENV_MAPPING.get(runtime.env, 2)  # Default to PROD (safest)
        
        # Health score (inverse of latency + errors)
        latency_factor = min(runtime.latency_ms / self.MAX_LATENCY, 1.0)
        error_factor = min(runtime.errors_last_min / self.MAX_ERRORS, 1.0)
        health_score = max(0.0, 1.0 - (latency_factor + error_factor) / 2.0)
        
        # Load factor (based on latency)
        load_factor = min(runtime.latency_ms / self.MAX_LATENCY, 1.0)
        
        # Error rate
        error_rate = min(runtime.errors_last_min / self.MAX_ERRORS, 1.0)
        
        # Worker utilization (normalized)
        worker_utilization = min(runtime.workers / self.MAX_WORKERS, 1.0)
        
        return RLState(
            app_hash=hash(runtime.app) % 1000,  # Simple app identifier
            env_level=env_level,
            health_score=health_score,
            load_factor=load_factor,
            error_rate=error_rate,
            worker_utilization=worker_utilization
        )
    
    def _noop_safe_state(self) -> RLState:
        """Return safe NOOP state for invalid payloads"""
        return RLState(
            app_hash=0,
            env_level=2,  # PROD level (most restrictive)
            health_score=0.0,  # Worst case
            load_factor=1.0,   # Max load
            error_rate=1.0,    # Max errors
            worker_utilization=1.0  # Max utilization
        )