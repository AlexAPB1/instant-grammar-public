#!/usr/bin/env python3
"""
Setup script for Instant Grammar application
"""

import os
import sys
import subprocess
import configparser

def install_requirements():
    """Install required packages"""
    print("Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install requirements: {e}")
        return False

def setup_config():
    """Setup configuration file"""
    print("\nSetting up configuration...")
    
    if os.path.exists('config.ini'):
        config = configparser.ConfigParser()
        config.read('config.ini')
        
        # Check if API key is set
        api_key = config.get('API', 'openai_api_key', fallback='')
        if api_key == 'YOUR_OPENAI_API_KEY_HERE' or not api_key:
            print("\n" + "="*50)
            print("IMPORTANT: You need to set your OpenAI API key!")
            print("="*50)
            print("1. Get your API key from: https://platform.openai.com/api-keys")
            print("2. Edit config.ini and replace 'YOUR_OPENAI_API_KEY_HERE' with your actual API key")
            print("3. Then run the application with: python instant_grammar.py")
            print("="*50)
        else:
            print("✓ Configuration already set up")
    else:
        print("✗ config.ini not found")
        return False
    
    return True

def main():
    """Main setup function"""
    print("Instant Grammar - Setup")
    print("="*30)
    
    # Check Python version
    if sys.version_info < (3, 7):
        print("✗ Python 3.7 or higher is required")
        sys.exit(1)
    
    print(f"✓ Python {sys.version.split()[0]} detected")
    
    # Install requirements
    if not install_requirements():
        sys.exit(1)
    
    # Setup configuration
    if not setup_config():
        sys.exit(1)
    
    print("\n" + "="*50)
    print("Setup completed successfully!")
    print("="*50)
    print("Next steps:")
    print("1. Make sure you've set your OpenAI API key in config.ini")
    print("2. Run: python instant_grammar.py")
    print("3. The application will start with a GUI and global hotkey support")
    print("\nDefault hotkey: Ctrl+Shift+R")
    print("="*50)

if __name__ == "__main__":
    main()