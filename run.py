#!/usr/bin/env python3
"""
Quick start script for SmartLead.
Run this to launch the Streamlit dashboard.
"""
import subprocess
import sys
from pathlib import Path

if __name__ == '__main__':
    dashboard_path = Path(__file__).parent / 'ui' / 'dashboard.py'
    
    if not dashboard_path.exists():
        print(f"Error: Dashboard not found at {dashboard_path}")
        sys.exit(1)
    
    print("🚀 Starting SmartLead Dashboard...")
    print("=" * 50)
    print("The dashboard will open in your browser automatically.")
    print("Press Ctrl+C to stop the server.")
    print("=" * 50)
    
    try:
        subprocess.run([sys.executable, '-m', 'streamlit', 'run', str(dashboard_path)])
    except KeyboardInterrupt:
        print("\n\n👋 Dashboard stopped. Goodbye!")


