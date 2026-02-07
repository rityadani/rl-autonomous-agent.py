#!/usr/bin/env python3
"""
Advanced RL Agent Dashboard Launcher
Enterprise-grade dashboard with analytics and real-time monitoring
"""
import os
import sys
import subprocess
import webbrowser
import time
import threading

def check_dependencies():
    """Check if required packages are installed"""
    required_packages = ['flask']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"[OK] {package} is installed")
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"[WARN] Missing packages: {', '.join(missing_packages)}")
        print("Installing missing packages...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install"] + missing_packages)
            print("[OK] All packages installed successfully")
            return True
        except subprocess.CalledProcessError:
            print("[ERROR] Failed to install packages")
            return False
    
    return True

def start_advanced_dashboard():
    """Start the Advanced RL Agent Dashboard"""
    print("\n" + "="*70)
    print("RL DECISION BRAIN - ADVANCED ENTERPRISE DASHBOARD")
    print("="*70)
    
    if not check_dependencies():
        print("Please install Flask manually: pip install flask")
        return
    
    print("\n[START] Starting advanced dashboard server...")
    print("[URL] Advanced Dashboard: http://localhost:5001")
    print("[INFO] Real-time Analytics & Charts")
    print("[INFO] Batch Controls & Optimization")
    print("[INFO] Learning Configuration")
    print("[INFO] System Logs & Monitoring")
    print("\nPress Ctrl+C to stop the server")
    print("-" * 70)
    
    # Features overview
    print("\n[FEATURES] ADVANCED CAPABILITIES:")
    print("  * Real-time Decision Analytics")
    print("  * Performance Metrics & Trends") 
    print("  * Learning Progress Visualization")
    print("  * Multi-Environment Control")
    print("  * Batch Decision Processing")
    print("  * Auto-Performance Optimization")
    print("  * System Health Monitoring")
    print("  * Advanced Logging & Alerts")
    print("-" * 70)
    
    try:
        # Open browser after a short delay
        def open_browser():
            time.sleep(3)
            webbrowser.open('http://localhost:5001')
            print("\n[BROWSER] Opened automatically")
        
        browser_thread = threading.Thread(target=open_browser)
        browser_thread.daemon = True
        browser_thread.start()
        
        # Import and run advanced dashboard
        from advanced_dashboard import app, initialize_integrations
        print("\n[INIT] Initializing integrations...")
        initialize_integrations()
        print("[OK] All integrations ready")
        
        print("\n[RUNNING] Advanced Dashboard is now running!")
        app.run(debug=False, host='0.0.0.0', port=5001)
        
    except KeyboardInterrupt:
        print("\n\n[STOP] Advanced Dashboard stopped by user")
        print("Thank you for using RL Decision Brain!")
    except Exception as e:
        print(f"\n[ERROR] Dashboard error: {e}")
        print("Make sure all RL agent files are present in the directory")

if __name__ == "__main__":
    start_advanced_dashboard()
