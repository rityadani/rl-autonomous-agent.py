"""
Test Script - RL Decision Brain Autonomy Gates
Demonstrates runtime truth ingestion and environment-based autonomy
"""
import logging
import json
from rl_decision_brain import RLDecisionBrain

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def test_runtime_payload_processing():
    """Test runtime truth ingestion with various payloads"""
    print("\n=== TESTING RUNTIME TRUTH INGESTION ===")
    
    agent = RLDecisionBrain()
    
    # Test valid payload
    valid_payload = {
        "app": "web-service",
        "env": "DEV",
        "state": "running",
        "latency_ms": 150.0,
        "errors_last_min": 2,
        "workers": 5
    }
    
    print("\n1. Testing valid payload:")
    print(f"Input: {json.dumps(valid_payload, indent=2)}")
    
    agent.configure_environment("DEV")
    decision, status = agent.process_runtime_payload(valid_payload)
    
    print(f"Decision: {decision.action.value}")
    print(f"Explanation: {decision.explanation}")
    print(f"Confidence: {decision.confidence}")
    
    # Test invalid payload (missing fields)
    invalid_payload = {
        "app": "web-service",
        "env": "DEV"
        # Missing required fields
    }
    
    print("\n2. Testing invalid payload (missing fields):")
    print(f"Input: {json.dumps(invalid_payload, indent=2)}")
    
    decision, status = agent.process_runtime_payload(invalid_payload)
    print(f"Decision: {decision.action.value}")
    print(f"Explanation: {decision.explanation}")
    
    # Test malformed payload
    malformed_payload = {
        "app": "web-service",
        "env": "DEV",
        "state": "running",
        "latency_ms": "not_a_number",  # Invalid type
        "errors_last_min": 2,
        "workers": 5
    }
    
    print("\n3. Testing malformed payload:")
    print(f"Input: {json.dumps(malformed_payload, indent=2)}")
    
    decision, status = agent.process_runtime_payload(malformed_payload)
    print(f"Decision: {decision.action.value}")
    print(f"Explanation: {decision.explanation}")

def test_autonomy_gates():
    """Test environment-based autonomy control"""
    print("\n=== TESTING AUTONOMY GATES ===")
    
    agent = RLDecisionBrain()
    
    test_payload = {
        "app": "critical-service",
        "env": "STAGE",
        "state": "degraded",
        "latency_ms": 800.0,  # High latency
        "errors_last_min": 15,  # High errors
        "workers": 3
    }
    
    environments = ["DEV", "STAGE", "PROD"]
    
    for env in environments:
        print(f"\n--- Testing {env} Environment ---")
        
        # Configure environment
        success = agent.configure_environment(env)
        print(f"Configuration successful: {success}")
        
        # Process same payload in different environments
        decision, status = agent.process_runtime_payload(test_payload)
        
        print(f"Environment: {env}")
        print(f"Can make decisions: {agent.autonomy_gate.can_make_decisions()}")
        print(f"Can learn: {agent.autonomy_gate.can_learn()}")
        print(f"NOOP first: {agent.autonomy_gate.should_noop_first()}")
        print(f"Autonomy level: {agent.autonomy_gate.get_autonomy_level().value}")
        print(f"Decision: {decision.action.value}")
        print(f"Explanation: {decision.explanation}")
        print(f"Requires confirmation: {decision.requires_confirmation}")

def test_learning_reintroduction():
    """Test DEV-only learning with execution feedback and hard caps"""
    print("\n=== TESTING LEARNING REINTRODUCTION (DEV ONLY) ===")
    
    agent = RLDecisionBrain()
    
    # Test learning in DEV
    print("\n1. Testing learning enabled in DEV:")
    agent.configure_environment("DEV")
    
    payload = {
        "app": "learning-test",
        "env": "DEV",
        "state": "running",
        "latency_ms": 900.0,  # High latency to trigger action
        "errors_last_min": 20,  # High errors
        "workers": 2
    }
    
    # Make decision
    decision, status = agent.process_runtime_payload(payload)
    print(f"Decision: {decision.action.value}")
    print(f"Explanation: {decision.explanation}")
    print(f"Learning enabled: {status['learning_stats']['enabled']}")
    print(f"Pending decisions: {status['pending_decisions']}")
    
    # Provide execution feedback
    agent.provide_execution_feedback("decision_1", True, {"outcome": "latency_improved"})
    
    # Check learning stats
    stats = agent.learning_engine.get_learning_stats()
    print(f"States learned: {stats['states_learned']}")
    print(f"Learning episodes: {stats['learning_episodes']}")
    
    # Test learning disabled in STAGE
    print("\n2. Testing learning disabled in STAGE:")
    agent.configure_environment("STAGE")
    
    decision, status = agent.process_runtime_payload(payload)
    print(f"Learning enabled: {status['learning_stats']['enabled']}")
    
    # Try to provide feedback (should be ignored)
    agent.provide_execution_feedback("decision_2", True, {"outcome": "success"})
    
    # Test hard caps
    print("\n3. Testing hard caps on learning:")
    agent.configure_environment("DEV")
    
    # Simulate many states to test cap
    for i in range(5):
        test_payload = {
            "app": f"test-app-{i}",
            "env": "DEV",
            "state": "running",
            "latency_ms": 100.0 + i * 100,
            "errors_last_min": i,
            "workers": 3 + i
        }
        decision, status = agent.process_runtime_payload(test_payload)
        agent.provide_execution_feedback(f"decision_{i+10}", i % 2 == 0, {"test": True})
    
    final_stats = agent.learning_engine.get_learning_stats()
    print(f"Final states learned: {final_stats['states_learned']}/{final_stats['max_states']}")
    print(f"Total learning episodes: {final_stats['learning_episodes']}")

def test_emergency_procedures():
    """Test emergency freeze and safety mechanisms"""
    print("\n=== TESTING EMERGENCY PROCEDURES ===")
    
    agent = RLDecisionBrain()
    agent.configure_environment("DEV")
    
    print("1. Normal operation:")
    status = agent._get_status()
    print(f"Autonomy level: {status['autonomy_status']['autonomy_level']}")
    print(f"Can decide: {status['autonomy_status']['can_decide']}")
    
    print("\n2. Emergency freeze:")
    agent.emergency_shutdown("Security incident detected")
    
    status = agent._get_status()
    print(f"Autonomy level: {status['autonomy_status']['autonomy_level']}")
    print(f"Can decide: {status['autonomy_status']['can_decide']}")
    print(f"Safety override: {status['autonomy_status']['safety_override']}")

def main():
    """Run all tests"""
    print("RL DECISION BRAIN - GUARDED AUTONOMY TESTING")
    print("=" * 50)
    
    test_runtime_payload_processing()
    test_autonomy_gates()
    test_learning_reintroduction()
    test_emergency_procedures()
    
    print("\n" + "=" * 50)
    print("ALL TESTS COMPLETED")
    print("Check logs above for detailed runtime truth → RL state conversion")
    print("Verify refusal, downgrade, and NOOP behavior patterns")

if __name__ == "__main__":
    main()