#!/usr/bin/env python3
"""
Setup script for Flask Blockchain Asset Tracker
This script helps you get started with the application.
"""

import os
import sys
import subprocess
import time

def print_banner():
    print("=" * 60)
    print("🚀 Flask Blockchain Asset Tracker - Setup")
    print("=" * 60)
    print()

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"   Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def check_node_installed():
    """Check if Node.js is installed"""
    try:
        result = subprocess.run(['node', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Node.js version: {result.stdout.strip()}")
            return True
        else:
            print("❌ Node.js not found")
            return False
    except FileNotFoundError:
        print("❌ Node.js not found. Please install Node.js to use Ganache.")
        return False

def install_ganache():
    """Install Ganache globally"""
    print("📦 Installing Ganache...")
    try:
        result = subprocess.run(['npm', 'install', '-g', 'ganache'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Ganache installed successfully")
            return True
        else:
            print(f"❌ Failed to install Ganache: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error installing Ganache: {e}")
        return False

def create_env_file():
    """Create .env file with default configuration"""
    env_content = """# Blockchain Asset Tracker Configuration
GANACHE_URL=http://127.0.0.1:7545
FLASK_SECRET_KEY=your-secret-key-change-this-in-production
FLASK_ENV=development
"""
    
    if not os.path.exists('.env'):
        with open('.env', 'w') as f:
            f.write(env_content)
        print("✅ Created .env file with default configuration")
    else:
        print("ℹ️  .env file already exists")

def start_ganache():
    """Start Ganache blockchain"""
    print("🔗 Starting Ganache blockchain...")
    try:
        # Start Ganache in the background
        process = subprocess.Popen(['ganache', '--port', '7545'], 
                                 stdout=subprocess.PIPE, 
                                 stderr=subprocess.PIPE)
        
        # Wait a moment for Ganache to start
        time.sleep(3)
        
        # Check if process is still running
        if process.poll() is None:
            print("✅ Ganache started successfully on port 7545")
            print("   Keep this terminal open to maintain the blockchain")
            return process
        else:
            print("❌ Failed to start Ganache")
            return None
    except Exception as e:
        print(f"❌ Error starting Ganache: {e}")
        return None

def main():
    print_banner()
    
    # Check prerequisites
    print("🔍 Checking prerequisites...")
    if not check_python_version():
        sys.exit(1)
    
    if not check_node_installed():
        print("\n📋 To install Node.js:")
        print("   - Visit: https://nodejs.org/")
        print("   - Download and install the LTS version")
        print("   - Restart your terminal and run this script again")
        sys.exit(1)
    
    # Check if Ganache is installed
    try:
        result = subprocess.run(['ganache', '--version'], capture_output=True, text=True)
        if result.returncode != 0:
            print("📦 Ganache not found. Installing...")
            if not install_ganache():
                sys.exit(1)
    except FileNotFoundError:
        print("📦 Ganache not found. Installing...")
        if not install_ganache():
            sys.exit(1)
    
    # Create .env file
    print("\n📝 Creating configuration...")
    create_env_file()
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Start Ganache: ganache --port 7545")
    print("2. Run the application: python app.py")
    print("3. Open your browser: http://localhost:5000")
    print("\n💡 Tips:")
    print("- Keep Ganache running while using the application")
    print("- The blockchain data will reset when Ganache is restarted")
    print("- This is a prototype - don't use for production data")

if __name__ == "__main__":
    main()
