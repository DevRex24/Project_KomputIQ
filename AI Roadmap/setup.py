#!/usr/bin/env python3
"""
Setup script for AI Roadmap Planner
Helps users configure their Gemini API key and environment variables
"""

import os
import sys

def create_env_file():
    """Create .env file with user input"""
    print("🚀 AI Roadmap Planner Setup")
    print("=" * 40)
    
    # Check if .env already exists
    if os.path.exists('.env'):
        print("⚠️  .env file already exists!")
        overwrite = input("Do you want to overwrite it? (y/N): ").lower()
        if overwrite != 'y':
            print("Setup cancelled.")
            return
    
    print("\n📋 Please provide the following information:")
    print("(Press Enter to use default values)")
    
    # Get Gemini API key
    print("\n🔑 Gemini API Key:")
    print("   Get your free API key from: https://makersuite.google.com/app/apikey")
    api_key = input("   Enter your Gemini API key: ").strip()
    
    if not api_key:
        print("   ❌ API key is required for AI features!")
        print("   Please get your API key and run setup again.")
        return
    
    # Get other configuration
    secret_key = input("   Flask Secret Key (default: random-key-123): ").strip() or "random-key-123"
    debug = input("   Debug mode (default: True): ").strip() or "True"
    host = input("   Host (default: 127.0.0.1): ").strip() or "127.0.0.1"
    port = input("   Port (default: 5000): ").strip() or "5000"
    
    # Create .env file
    env_content = f"""# Gemini API Configuration
# Get your API key from: https://makersuite.google.com/app/apikey
GEMINI_API_KEY={api_key}

# Flask Configuration
SECRET_KEY={secret_key}

# Application Configuration
DEBUG={debug}
HOST={host}
PORT={port}
"""
    
    try:
        with open('.env', 'w') as f:
            f.write(env_content)
        
        print("\n✅ .env file created successfully!")
        print(f"   📁 Location: {os.path.abspath('.env')}")
        
        # Test configuration
        print("\n🧪 Testing configuration...")
        os.environ['GEMINI_API_KEY'] = api_key
        
        try:
            from app import model
            if model:
                print("   ✅ Gemini API connection successful!")
            else:
                print("   ⚠️  Gemini API connection failed, but app will work with fallback")
        except Exception as e:
            print(f"   ⚠️  Configuration test failed: {e}")
            print("   The app will still work, but AI features may not function properly.")
        
        print("\n🎉 Setup complete! You can now run the application:")
        print("   python app.py")
        
    except Exception as e:
        print(f"❌ Error creating .env file: {e}")
        return

def check_dependencies():
    """Check if all required packages are installed"""
    print("\n📦 Checking dependencies...")
    
    required_packages = [
        'flask',
        'flask_wtf',
        'wtforms',
        'google.generativeai'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'google.generativeai':
                import google.generativeai
            elif package == 'flask_wtf':
                import flask_wtf
            elif package == 'wtforms':
                import wtforms
            else:
                __import__(package)
            print(f"   ✅ {package}")
        except ImportError:
            print(f"   ❌ {package}")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠️  Missing packages: {', '.join(missing_packages)}")
        print("   Install them with: pip install -r requirements.txt")
        return False
    else:
        print("   ✅ All dependencies are installed!")
        return True

def main():
    """Main setup function"""
    print("🤖 AI Roadmap Planner - Setup Wizard")
    print("=" * 50)
    
    # Check dependencies first
    if not check_dependencies():
        print("\n❌ Please install missing dependencies first.")
        return
    
    # Create environment file
    create_env_file()

if __name__ == "__main__":
    main()
