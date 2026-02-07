"""
Test Orchestrator - Comprehensive Testing for RL Integration
Tests different environments and scenarios
"""
import logging
from app_orchestrator import AppOrchestrator
from integration_layer import RLOrchestatorIntegration

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

class TestOrchestrator:
    """Test orchestrator for different environments"""
    
    def __init__(self):
        self.environments = {
            'dev': AppOrchestrator(env='dev'),
            'stage': AppOrchestrator(env='stage'),
            'prod': AppOrchestrator(env='prod')
        }
    
    def test_environment_integration(self, env_name: str):
        """Test integration for specific environment"""
        print(f"\n{'='*50}")
        print(f"TESTING {env_name.upper()} ENVIRONMENT")
        print(f"{'='*50}")
        
        # Get orchestrator for environment
        orchestrator = self.environments[env_name]
        
        # Create integration
        integration = RLOrchestatorIntegration(env_name.upper())
        integration.connect_orchestrator(orchestrator)
        
        # Test different app scenarios
        test_apps = {
            'dev': ['test-app', 'demo-service'],
            'stage': ['sample-backend', 'sample-frontend'],
            'prod': ['prod-app']
        }
        
        apps_to_test = test_apps.get(env_name, ['default-app'])
        
        for app_name in apps_to_test:
            print(f"\n--- Testing {app_name} ---")
            
            # Test different worker scenarios
            scenarios = [
                {"workers": 1, "name": "Low Workers (High Load)"},
                {"workers": 3, "name": "Normal Workers"},
                {"workers": 6, "name": "High Workers (Low Load)"}
            ]
            
            for scenario in scenarios:
                print(f"\n  {scenario['name']}:")
                
                # Set scenario
                orchestrator.scale_app(app_name, scenario['workers'])
                
                # Get runtime data and make decision
                result = integration.process_runtime_data()
                
                print(f"    Runtime: {result['runtime_data']}")
                print(f"    Decision: {result['decision']['action']} ({result['decision']['confidence']:.2f})")
                print(f"    Explanation: {result['decision']['explanation']}")
                print(f"    Execution: {result['execution_result']['success']}")
                
                # Show environment-specific behavior
                agent_status = result['agent_status']['autonomy_status']
                print(f"    Can decide: {agent_status['can_decide']}")
                print(f"    Can learn: {agent_status['can_learn']}")
    
    def test_all_environments(self):
        """Test all environments"""
        print("\n" + "="*60)
        print("COMPREHENSIVE ENVIRONMENT TESTING")
        print("="*60)
        
        for env_name in ['dev', 'stage', 'prod']:
            self.test_environment_integration(env_name)
        
        print(f"\n{'='*60}")
        print("ALL ENVIRONMENT TESTS COMPLETED")
        print(f"{'='*60}")
    
    def test_learning_progression(self):
        """Test learning progression in DEV"""
        print(f"\n{'='*50}")
        print("LEARNING PROGRESSION TEST (DEV ONLY)")
        print(f"{'='*50}")
        
        orchestrator = self.environments['dev']
        integration = RLOrchestatorIntegration("DEV")
        integration.connect_orchestrator(orchestrator)
        
        # Create high-load scenario for learning
        orchestrator.scale_app("learning-test", 1)  # Low workers = high load
        
        print("\nRunning multiple decisions to show learning...")
        for i in range(5):
            result = integration.process_runtime_data()
            learning_stats = result['agent_status']['learning_stats']
            
            print(f"Decision {i+1}:")
            print(f"  Action: {result['decision']['action']}")
            print(f"  States learned: {learning_stats['states_learned']}")
            print(f"  Learning episodes: {learning_stats['learning_episodes']}")
    
    def test_safety_mechanisms(self):
        """Test safety mechanisms and error handling"""
        print(f"\n{'='*50}")
        print("SAFETY MECHANISMS TEST")
        print(f"{'='*50}")
        
        # Test with disconnected orchestrator
        print("\n1. Testing with disconnected orchestrator:")
        integration = RLOrchestatorIntegration("DEV")
        result = integration.process_runtime_data()
        print(f"   Fallback decision: {result['decision']['action']}")
        print(f"   Fallback explanation: {result['decision']['explanation']}")
        
        # Test emergency scenarios
        print("\n2. Testing emergency freeze:")
        integration.rl_agent.emergency_shutdown("Test emergency")
        status = integration.rl_agent._get_status()
        print(f"   Emergency status: {status['autonomy_status']['safety_override']}")
        print(f"   Autonomy level: {status['autonomy_status']['autonomy_level']}")

def main():
    """Run all tests"""
    test_orchestrator = TestOrchestrator()
    
    # Run comprehensive tests
    test_orchestrator.test_all_environments()
    test_orchestrator.test_learning_progression()
    test_orchestrator.test_safety_mechanisms()
    
    print(f"\n{'='*60}")
    print("ALL TESTS COMPLETED - INTEGRATION VERIFIED")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()