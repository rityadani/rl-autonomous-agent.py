"""
RL Agent Dashboard - Web Interface
Real-time monitoring and control for autonomous RL agent
"""
from flask import Flask, render_template, jsonify, request
import json
import time
from datetime import datetime
from integration_layer import RLOrchestatorIntegration
from app_orchestrator import AppOrchestrator

app = Flask(__name__)

# Global integration instances
integrations = {
    'dev': None,
    'stage': None,
    'prod': None
}

def initialize_integrations():
    """Initialize integrations for all environments"""
    global integrations
    
    for env in ['dev', 'stage', 'prod']:
        orchestrator = AppOrchestrator(env=env)
        integration = RLOrchestatorIntegration(env.upper())
        integration.connect_orchestrator(orchestrator)
        integrations[env] = integration

@app.route('/')
def dashboard():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/status')
def get_status():
    """Get overall system status"""
    if not integrations['dev']:
        initialize_integrations()
    
    status = {}
    for env, integration in integrations.items():
        if integration:
            env_status = integration.get_integration_status()
            status[env] = {
                'environment': env.upper(),
                'connected': env_status['orchestrator_connected'],
                'autonomy_level': env_status['agent_status']['autonomy_status']['autonomy_level'],
                'can_decide': env_status['agent_status']['autonomy_status']['can_decide'],
                'can_learn': env_status['agent_status']['autonomy_status']['can_learn'],
                'decision_count': env_status['agent_status']['decision_count'],
                'learning_stats': env_status['agent_status'].get('learning_stats', {})
            }
    
    return jsonify(status)

@app.route('/api/runtime/<env>')
def get_runtime_data(env):
    """Get runtime data for specific environment"""
    if env not in integrations or not integrations[env]:
        return jsonify({'error': 'Environment not found'}), 404
    
    try:
        result = integrations[env].process_runtime_data()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/decision/<env>')
def make_decision(env):
    """Make decision for specific environment"""
    if env not in integrations or not integrations[env]:
        return jsonify({'error': 'Environment not found'}), 404
    
    try:
        result = integrations[env].process_runtime_data()
        return jsonify({
            'timestamp': datetime.now().isoformat(),
            'environment': env.upper(),
            'decision': result['decision'],
            'runtime_data': result['runtime_data'],
            'execution_result': result['execution_result']
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/emergency/<env>', methods=['POST'])
def emergency_freeze(env):
    """Emergency freeze for specific environment"""
    if env not in integrations or not integrations[env]:
        return jsonify({'error': 'Environment not found'}), 404
    
    reason = request.json.get('reason', 'Manual emergency freeze')
    
    try:
        integrations[env].rl_agent.emergency_shutdown(reason)
        return jsonify({
            'success': True,
            'message': f'Emergency freeze activated for {env.upper()}',
            'reason': reason,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/apps/<env>')
def get_apps(env):
    """Get applications for specific environment"""
    if env not in integrations or not integrations[env]:
        return jsonify({'error': 'Environment not found'}), 404
    
    try:
        apps = integrations[env].orchestrator.list_apps()
        return jsonify(apps)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    initialize_integrations()
    app.run(debug=True, host='0.0.0.0', port=5000)