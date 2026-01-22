"""
Simple startup script for Sri Lankan Science Chatbot
"""

import subprocess
import sys
import os

def main():
    print("🇱🇰 Sri Lankan Science Chatbot - Starting up... 🇱🇰")
    
    # Change to project directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    print(f"Working directory: {os.getcwd()}")
    
    # Check if required modules exist
    required_modules = ['flask', 'flask_cors']
    missing_modules = []
    
    for module in required_modules:
        try:
            __import__(module)
            print(f"✅ {module} - Available")
        except ImportError:
            print(f"❌ {module} - Missing")
            missing_modules.append(module)
    
    if missing_modules:
        print(f"\n📦 Installing missing modules: {', '.join(missing_modules)}")
        try:
            subprocess.run([sys.executable, '-m', 'pip', 'install'] + missing_modules, check=True)
            print("✅ Installation completed")
        except Exception as e:
            print(f"❌ Installation failed: {e}")
            return 1
    
    # Start the server
    try:
        print("\n🚀 Starting API server...")
        print("📍 Server will be available at: http://localhost:5001")
        print("🌐 Frontend available at: http://localhost:5001/frontend/index.html")
        print("⏹ Press Ctrl+C to stop the server")
        print("=" * 50)
        
        # Import and run the server
        from api_server import app
        app.run(debug=True, host='0.0.0.0', port=5001)
        
    except Exception as e:
        print(f"❌ Failed to start server: {e}")
        return 1

if __name__ == '__main__':
    main()