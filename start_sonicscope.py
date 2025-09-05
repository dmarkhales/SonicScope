#!/usr/bin/env python3
"""
SonicScope Startup Script
Quick launcher for the SonicScope Audio Analysis System
"""

import subprocess
import sys
import os

def check_dependencies():
    """Check if required packages are installed"""
    required = ['flask', 'werkzeug']
    missing = []
    
    for pkg in required:
        try:
            __import__(pkg)
        except ImportError:
            missing.append(pkg)
    
    if missing:
        print(f"📦 Installing missing packages: {', '.join(missing)}")
        for pkg in missing:
            subprocess.run([sys.executable, "-m", "pip", "install", pkg])

def main():
    print("🚀 SonicScope Audio Analysis System")
    print("=" * 50)
    print("🎵 A futuristic audio intelligence platform")
    print("🏢 Built for business meeting analysis")
    print("=" * 50)
    
    # Check dependencies
    print("🔍 Checking dependencies...")
    check_dependencies()
    
    # Start SonicScope
    print("🌟 Starting SonicScope...")
    print("🌐 Access at: http://localhost:3000")
    print("📱 Features available:")
    print("   • Sound Lab - Audio file analysis")
    print("   • Live Studio - Real-time transcription")
    print("   • Action Items - Task management")
    print("   • Settings - Customization")
    print("\n⚡ Press Ctrl+C to stop")
    print("-" * 50)
    
    try:
        # Change to the SonicScope directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        os.chdir(script_dir)
        
        # Run the Flask application
        subprocess.run([sys.executable, "sonicscope_app.py"])
    except KeyboardInterrupt:
        print("\n👋 SonicScope shutting down...")
        print("Thank you for using SonicScope! 🎵")

if __name__ == "__main__":
    main()
