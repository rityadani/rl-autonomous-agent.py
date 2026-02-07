"""
Integration Layer - RL Agent with Shivam's Orchestrator
Connects autonomous RL agent with real runtime system
"""
import logging
import sys
import os
from typing import Dict, Any, Optional
from rl_decision_brain import RLDecisionBrain
from app_orchestrator import AppOrchestrator

logger = logging.getLogger(__name__)

class RLOrchestatorIntegration:
    """Integration between RL Agent and Shivam's Orchestrator"""
    
    def __init__(self, environment: str = "DEV"):
        self.rl_agent = RLDecisionBrain()
        self.rl_agent.configure_environment(environment)
        self.orchestrator = None  # Will be initialized with Shivam's code
        
        logger.info(f"RL-Orchestrator Integration initialized for {environment}")
    
    def connect_orchestrator(self, orchestrator_instance):
        """Connect to Shivam's orchestrator instance"""
        self.orchestrator = orchestrator_instance
        logger.info("Connected to orchestrator")
    
    def process_runtime_data(self) -> Dict[str, Any]:
        """Main integration loop - get data, make decision, execute"""
        try:
            # Get runtime data from Shivam's orchestrator
            runtime_data = self._get_runtime_metrics()
            
            # Process through RL agent
            decision, status = self.rl_agent.process_runtime_payload(runtime_data)
            
            # Execute action through orchestrator
            execution_result = self._execute_action(decision)
            
            # Provide feedback for learning
            self._provide_feedback(decision, execution_result)
            
            return {
                "runtime_data": runtime_data,
                "decision": {
                    "action": decision.action.value,
                    "confidence": decision.confidence,
                    "explanation": decision.explanation,
                    "requires_confirmation": decision.requires_confirmation
                },
                "execution_result": execution_result,
                "agent_status": status
            }
            
        except Exception as e:
            logger.error(f"Integration error: {e}")
            return self._safe_fallback()
    
    def _get_runtime_metrics(self) -> Dict[str, Any]:
        """Get runtime metrics from Shivam's system"""
        if not self.orchestrator:
            # Fallback to mock data for testing
            return {
                "app": "test-service",
                "env": "DEV",
                "state": "running", 
                "latency_ms": 150.0,
                "errors_last_min": 2,
                "workers": 5
            }
        
        # Get real runtime metrics from Shivam's orchestrator
        return self.orchestrator.get_runtime_metrics()
    
    def _execute_action(self, decision) -> Dict[str, Any]:
        """Execute action through Shivam's orchestrator"""
        if not self.orchestrator:
            logger.info(f"Mock execution: {decision.action.value}")
            return {"success": True, "message": "Mock execution successful"}
        
        # Execute real actions through Shivam's orchestrator
        try:
            if decision.action.value == "scale_up":
                return self.orchestrator.scale_up()
            elif decision.action.value == "scale_down":
                return self.orchestrator.scale_down()
            elif decision.action.value == "restart":
                return self.orchestrator.restart_service()
            else:  # noop
                return {"success": True, "action": "noop", "message": "No action taken"}
        except Exception as e:
            logger.error(f"Action execution failed: {e}")
            return {"success": False, "error": str(e)}
    
    def _provide_feedback(self, decision, execution_result):
        """Provide execution feedback to RL agent for learning"""
        success = execution_result.get("success", False)
        decision_id = f"decision_{self.rl_agent.decision_count}"
        
        self.rl_agent.provide_execution_feedback(
            decision_id, 
            success, 
            execution_result
        )
    
    def _safe_fallback(self) -> Dict[str, Any]:
        """Safe fallback in case of integration errors"""
        return {
            "runtime_data": {},
            "decision": {
                "action": "noop",
                "confidence": 1.0,
                "explanation": "Integration error - safe fallback",
                "requires_confirmation": False
            },
            "execution_result": {"success": False, "error": "Integration failure"},
            "agent_status": self.rl_agent._get_status()
        }
    
    def get_integration_status(self) -> Dict[str, Any]:
        """Get current integration status"""
        return {
            "orchestrator_connected": self.orchestrator is not None,
            "agent_status": self.rl_agent._get_status(),
            "integration_ready": True
        }

# Example usage and testing
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Initialize integration
    integration = RLOrchestatorIntegration("DEV")
    
    # Test integration without orchestrator (mock mode)
    print("Testing integration in mock mode:")
    result = integration.process_runtime_data()
    print(f"Result: {result}")
    
    # Get status
    status = integration.get_integration_status()
    print(f"Integration Status: {status}")