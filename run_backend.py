#!/usr/bin/env python
"""
Simple script to run the AI Job Agent backend
"""
import subprocess
import sys
import os

def main():
    print("🚀 Starting AI Job Agent Backend...")
    
    # Check if we're in the right directory
    if not os.path.exists("backend"):
        print("❌ Error: 'backend' folder not found!")
        print("💡 Run this script from project root (same level as backend folder)")
        return
    
    os.chdir("backend")
    
    # Check if main.py exists
    if not os.path.exists("main.py"):
        print("❌ Error: main.py not found in backend folder!")
        return
    
    print("✅ Backend folder found")
    print("✅ main.py found")
    
    # Try to run the server
    try:
        print("\n" + "="*50)
        print("🤖 AI JOB AGENT STARTING...")
        print("="*50)
        print("📡 Server will run at: http://127.0.0.1:8000")
        print("📖 API Docs: http://127.0.0.1:8000/docs")
        print("🛑 Press CTRL+C to stop")
        print("="*50 + "\n")
        
        # Run the server
        subprocess.run([sys.executable, "main.py"])
        
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()