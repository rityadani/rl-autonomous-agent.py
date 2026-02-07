#!/usr/bin/env python3
"""
RL Agent Dashboard Launcher
Quick start script for the autonomous agent dashboard
"""
import os
import sys
import subprocess
import webbrowser
import time

def check_dependencies():
    """Check if Flask is installed"""
    try:
        import flask
        print("✅ Flask is installed")
        return True
    except ImportError:
        print("❌ Flask not found. Installing...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "flask"])
            print("✅ Flask installed successfully")
            return True
        except subprocess.CalledProcessError:
            print("❌ Failed to install Flask")
            return False

def start_dashboard():
    """Start the RL Agent Dashboard"""
    print("\n" + "="*60)
    print("🤖 RL DECISION BRAIN DASHBOARD")
    print("="*60)
    
    if not check_dependencies():
        print("Please install Flask manually: pip install flask")
        return
    
    print("\n🚀 Starting dashboard server...")
    print("📊 Dashboard will be available at: http://localhost:5000")
    print("🔄 Auto-refresh every 5 seconds")
    print("⚡ Real-time agent monitoring")
    print("\nPress Ctrl+C to stop the server")
    print("-" * 60)
    
    # Start dashboard
    try:
        # Open browser after a short delay
        import threading
        def open_browser():
            time.sleep(2)
            webbrowser.open('http://localhost:5000')
        
        browser_thread = threading.Thread(target=open_browser)
        browser_thread.daemon = True
        browser_thread.start()
        
        # Import and run dashboard
        from dashboard import app, initialize_integrations
        initialize_integrations()
        app.run(debug=False, host='0.0.0.0', port=5000)
        
    except KeyboardInterrupt:
        print("\n\n🛑 Dashboard stopped by user")
    except Exception as e:
        print(f"\n❌ Dashboard error: {e}")
        print("Make sure all RL agent files are present in the directory")

if __name__ == "__main__":
    start_dashboard()