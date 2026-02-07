#!/usr/bin/env python3
"""App Orchestrator - Deploy, Stop, Scale applications"""
import json
import os
import subprocess
import time
from typing import Dict, Any, Optional

class AppOrchestrator:
    """Orchestrates application lifecycle: deploy, stop, scale."""
    
    def __init__(self, env='dev'):
        self.env = env
        self.state_file = f'app_state_{env}.json'
        self._load_state()
    
    def _load_state(self):
        """Load current app state."""
        if os.path.exists(self.state_file):
            try:
                with open(self.state_file, 'r') as f:
                    self.state = json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                self.state = {'apps': {}}
                self._save_state()
        else:
            self.state = {'apps': {}}
            self._save_state()
    
    def _save_state(self):
        """Save current app state."""
        try:
            with open(self.state_file, 'w') as f:
                json.dump(self.state, f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save state: {e}")
    
    def get_runtime_metrics(self, app_name: str = "default-app") -> Dict[str, Any]:
        """Get runtime metrics for RL agent"""
        app_state = self.state['apps'].get(app_name, {})
        
        # Simulate runtime metrics based on app state
        workers = app_state.get('workers', 1)
        status = app_state.get('status', 'running')
        
        # Mock latency and errors based on workers and status
        if status == 'stopped':
            latency_ms = 0.0
            errors_last_min = 0
        elif workers < 2:
            latency_ms = 300.0  # High latency with low workers
            errors_last_min = 5
        elif workers > 5:
            latency_ms = 50.0   # Low latency with many workers
            errors_last_min = 0
        else:
            latency_ms = 150.0  # Normal latency
            errors_last_min = 1
        
        return {
            "app": app_name,
            "env": self.env.upper(),
            "state": status,
            "latency_ms": latency_ms,
            "errors_last_min": errors_last_min,
            "workers": workers
        }
    
    def scale_up(self, app_name: str = "default-app") -> Dict[str, Any]:
        """Scale up application"""
        if app_name not in self.state['apps']:
            self.state['apps'][app_name] = {'status': 'running', 'workers': 1}
        
        current_workers = self.state['apps'][app_name].get('workers', 1)
        new_workers = min(current_workers + 1, 10)  # Max 10 workers
        
        return self.scale_app(app_name, new_workers)
    
    def scale_down(self, app_name: str = "default-app") -> Dict[str, Any]:
        """Scale down application"""
        if app_name not in self.state['apps']:
            return {'success': False, 'error': f'{app_name} not found'}
        
        current_workers = self.state['apps'][app_name].get('workers', 1)
        new_workers = max(current_workers - 1, 1)  # Min 1 worker
        
        return self.scale_app(app_name, new_workers)
    
    def restart_service(self, app_name: str = "default-app") -> Dict[str, Any]:
        """Restart application service"""
        if app_name not in self.state['apps']:
            self.state['apps'][app_name] = {'status': 'running', 'workers': 1}
        
        # Simulate restart
        self.state['apps'][app_name]['status'] = 'running'
        self.state['apps'][app_name]['restarted_at'] = time.time()
        self._save_state()
        
        return {
            'success': True,
            'app_name': app_name,
            'action': 'restart',
            'status': 'running'
        }
    
    def scale_app(self, app_name: str, workers: int) -> Dict[str, Any]:
        """Scale application to specified number of workers."""
        if app_name not in self.state['apps']:
            self.state['apps'][app_name] = {'status': 'running', 'workers': 1}
        
        if workers < 1:
            return {'success': False, 'error': 'Workers must be >= 1'}
        
        current_workers = self.state['apps'][app_name].get('workers', 1)
        
        # Update state
        self.state['apps'][app_name]['workers'] = workers
        self.state['apps'][app_name]['scaled_at'] = time.time()
        self._save_state()
        
        return {
            'success': True,
            'app_name': app_name,
            'previous_workers': current_workers,
            'current_workers': workers,
            'action': 'scale'
        }
    
    def get_app_status(self, app_name: str) -> Optional[Dict[str, Any]]:
        """Get current status of application."""
        return self.state['apps'].get(app_name)
    
    def list_apps(self) -> Dict[str, Any]:
        """List all managed applications."""
        return self.state['apps']