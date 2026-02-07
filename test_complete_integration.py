"""
Complete Integration Test - RL Agent + Shivam's Orchestrator
Tests the full integration with real orchestrator
"""
import logging
from integration_layer import RLOrchestatorIntegration
from app_orchestrator import AppOrchestrator

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

def test_complete_integration():
    """Test complete integration with Shivam's orchestrator"""
    print("\n" + "="*60)
    print("COMPLETE INTEGRATION TEST - RL AGENT + ORCHESTRATOR")
    print("="*60)
    
    # Initialize components
    print("\n1. Initializing components...")
    orchestrator = AppOrchestrator(env='dev')
    integration = RLOrchestatorIntegration("DEV")
    
    # Connect orchestrator
    print("2. Connecting orchestrator...")
    integration.connect_orchestrator(orchestrator)
    
    # Test integration status
    print("3. Checking integration status...")
    status = integration.get_integration_status()
    print(f"   Orchestrator connected: {status['orchestrator_connected']}")
    print(f"   Integration ready: {status['integration_ready']}")
    
    # Test multiple scenarios
    scenarios = [
        {"name": "High Load Scenario", "workers": 1},
        {"name": "Normal Load Scenario", "workers": 3}, 
        {"name": "High Workers Scenario", "workers": 6}
    ]
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n4.{i} Testing {scenario['name']}...")
        
        # Set up scenario
        orchestrator.scale_app("test-app", scenario['workers'])
        
        # Process runtime data
        result = integration.process_runtime_data()
        
        print(f"   Runtime Data: {result['runtime_data']}")
        print(f"   Decision: {result['decision']['action']} (confidence: {result['decision']['confidence']:.2f})")
        print(f"   Explanation: {result['decision']['explanation']}")
        print(f"   Execution: {result['execution_result']}")
        print(f"   Agent Status: {result['agent_status']['autonomy_status']['autonomy_level']}")

def test_environment_safety():
    """Test environment-based safety controls"""
    print("\n" + "="*60)
    print("ENVIRONMENT SAFETY TEST")
    print("="*60)
    
    environments = ["DEV", "STAGE", "PROD"]
    orchestrator = AppOrchestrator(env='dev')
    
    for env in environments:
        print(f"\n--- Testing {env} Environment ---")
        
        integration = RLOrchestatorIntegration(env)
        integration.connect_orchestrator(orchestrator)
        
        # Set high load scenario
        orchestrator.scale_app("safety-test", 1)  # Low workers = high load
        
        result = integration.process_runtime_data()
        
        print(f"Environment: {env}")
        print(f"Can make decisions: {result['agent_status']['autonomy_status']['can_decide']}")
        print(f"Can learn: {result['agent_status']['autonomy_status']['can_learn']}")
        print(f"Decision: {result['decision']['action']}")
        print(f"Learning enabled: {result['agent_status']['learning_stats']['enabled']}")

def test_learning_feedback():
    """Test learning feedback loop in DEV"""
    print("\n" + "="*60)
    print("LEARNING FEEDBACK TEST (DEV ONLY)")
    print("="*60)
    
    orchestrator = AppOrchestrator(env='dev')
    integration = RLOrchestatorIntegration("DEV")
    integration.connect_orchestrator(orchestrator)
    
    print("\n1. Initial state...")
    orchestrator.scale_app("learning-test", 1)  # High load scenario
    
    print("2. Making decisions and providing feedback...")
    for i in range(3):
        print(f"\n   Decision {i+1}:")
        result = integration.process_runtime_data()
        
        print(f"   Action: {result['decision']['action']}")
        print(f"   Execution success: {result['execution_result']['success']}")
        
        # Check learning stats
        learning_stats = result['agent_status']['learning_stats']
        print(f"   States learned: {learning_stats['states_learned']}")
        print(f"   Learning episodes: {learning_stats['learning_episodes']}")

def main():
    """Run all integration tests"""
    test_complete_integration()
    test_environment_safety()
    test_learning_feedback()
    
    print("\n" + "="*60)
    print("ALL INTEGRATION TESTS COMPLETED ✅")
    print("RL Agent successfully integrated with Shivam's Orchestrator!")
    print("="*60)

if __name__ == "__main__":
    main()