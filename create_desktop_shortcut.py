#!/usr/bin/env python3
"""
Create desktop shortcut for Instant Grammar executable
"""

import os
import sys
from pathlib import Path

def create_shortcut():
    """Create desktop shortcut for the executable"""
    try:
        import win32com.client
    except ImportError:
        print("Installing pywin32 for shortcut creation...")
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pywin32"])
        import win32com.client
    
    # Get desktop path
    desktop = Path.home() / "Desktop"
    
    # Find the executable
    exe_path = None
    possible_paths = [
        Path("InstantGrammar_Package/InstantGrammar.exe"),
        Path("dist/InstantGrammar.exe"),
        Path("InstantGrammar.exe")
    ]
    
    for path in possible_paths:
        if path.exists():
            exe_path = path.absolute()
            break
    
    if not exe_path:
        print("❌ Could not find InstantGrammar.exe")
        print("Please build the executable first using build_exe.py")
        return False
    
    # Create shortcut
    shortcut_path = desktop / "Instant Grammar.lnk"
    
    shell = win32com.client.Dispatch("WScript.Shell")
    shortcut = shell.CreateShortCut(str(shortcut_path))
    shortcut.Targetpath = str(exe_path)
    shortcut.WorkingDirectory = str(exe_path.parent)
    shortcut.Description = "Instant Grammar - AI-powered text rewriting tool"
    shortcut.save()
    
    print(f"✅ Desktop shortcut created: {shortcut_path}")
    return True

def create_start_menu_shortcut():
    """Create Start Menu shortcut"""
    try:
        import win32com.client
        
        # Get Start Menu path
        start_menu = Path.home() / "AppData/Roaming/Microsoft/Windows/Start Menu/Programs"
        
        # Find the executable
        exe_path = None
        possible_paths = [
            Path("InstantGrammar_Package/InstantGrammar.exe"),
            Path("dist/InstantGrammar.exe"),
            Path("InstantGrammar.exe")
        ]
        
        for path in possible_paths:
            if path.exists():
                exe_path = path.absolute()
                break
        
        if not exe_path:
            return False
        
        # Create shortcut
        shortcut_path = start_menu / "Instant Grammar.lnk"
        
        shell = win32com.client.Dispatch("WScript.Shell")
        shortcut = shell.CreateShortCut(str(shortcut_path))
        shortcut.Targetpath = str(exe_path)
        shortcut.WorkingDirectory = str(exe_path.parent)
        shortcut.Description = "Instant Grammar - AI-powered text rewriting tool"
        shortcut.save()
        
        print(f"✅ Start Menu shortcut created: {shortcut_path}")
        return True
        
    except Exception as e:
        print(f"⚠️  Could not create Start Menu shortcut: {e}")
        return False

def main():
    """Main function"""
    print("Creating shortcuts for Instant Grammar...")
    print("=" * 40)
    
    success = True
    
    # Create desktop shortcut
    if not create_shortcut():
        success = False
    
    # Create Start Menu shortcut
    create_start_menu_shortcut()
    
    if success:
        print("\n🎉 Shortcuts created successfully!")
        print("You can now launch Instant Grammar from:")
        print("  • Desktop shortcut")
        print("  • Start Menu")
    else:
        print("\n❌ Failed to create shortcuts")
    
    return success

if __name__ == "__main__":
    main()
    input("Press Enter to exit...")