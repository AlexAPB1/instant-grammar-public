#!/usr/bin/env python3
"""
Simple build script that avoids cleanup issues
"""

import sys
import subprocess
from pathlib import Path

def build_simple():
    """Simple build without cleanup that can cause permission issues"""
    print("Building InstantGrammar.exe...")
    print("This may take a few minutes...")
    print()
    
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--windowed", 
        "--name=InstantGrammar",
        "--noconfirm",
        
        # Exclude heavy packages
        "--exclude-module=torch",
        "--exclude-module=transformers",
        "--exclude-module=tensorflow", 
        "--exclude-module=pandas",
        "--exclude-module=numpy",
        "--exclude-module=scipy",
        "--exclude-module=sklearn",
        "--exclude-module=matplotlib",
        "--exclude-module=PIL",
        "--exclude-module=jupyter",
        
        # Don't bundle config.ini - let it be external for user customization
        "instant_grammar.py"
    ]
    
    try:
        print("Running build command...")
        result = subprocess.run(cmd, text=True)
        
        if result.returncode == 0:
            exe_path = Path("dist/InstantGrammar.exe")
            if exe_path.exists():
                size_mb = exe_path.stat().st_size / (1024*1024)
                print("\n✅ SUCCESS! Executable created:")
                print(f"📁 Location: {exe_path}")  
                print(f"📏 Size: {size_mb:.1f} MB")
                return True
        
        print("❌ Build may have failed - check output above")
        return False
        
    except Exception as e:
        print(f"❌ Build error: {e}")
        return False

if __name__ == "__main__":
    print("InstantGrammar - Simple Build")
    print("=" * 30)
    
    if build_simple():
        print("\n🎉 Build completed!")
        print("You can now run dist/InstantGrammar.exe")
    else:
        print("\n❌ Build failed")
    
    input("Press Enter to exit...")