#!/usr/bin/env python3
"""
Simple distribution creator that avoids cleanup issues
"""

import shutil
import zipfile
from pathlib import Path
import time

def create_simple_distribution():
    """Create distribution without folder cleanup issues"""
    print("Creating Instant Grammar distribution package...")
    
    # Check if executable exists
    exe_path = Path("dist/InstantGrammar.exe")
    
    if not exe_path.exists():
        print("❌ InstantGrammar.exe not found in dist/ folder")
        print("Please build the executable first using build_simple.py")
        return False
    
    # Create unique folder name to avoid conflicts
    timestamp = int(time.time())
    dist_folder = Path(f"InstantGrammar_Package_{timestamp}")
    dist_folder.mkdir()
    
    print(f"📁 Created folder: {dist_folder}")
    
    # Copy executable (config is now embedded!)
    shutil.copy2(exe_path, dist_folder / "InstantGrammar.exe")
    print("✓ Copied executable (config embedded - no external files needed!)")
    
    # Create simple README
    readme_text = """Instant Grammar - AI Text Rewriting Tool

QUICK START:
1. Run InstantGrammar.exe
2. Enter your OpenAI API key in the application
3. Click "Save & Test" to validate
4. Select text anywhere and press Ctrl+Shift+R

GET API KEY:
- Go to https://platform.openai.com/api-keys
- Create account and generate new key
- Copy the key (starts with "sk-")

HOW TO USE:
- Select text in any application
- Press Ctrl+Shift+R
- Text gets rewritten automatically!

REQUIREMENTS:
- Windows 10/11
- Internet connection
- OpenAI API key (paid service)

TROUBLESHOOTING:
- "No text selected": Highlight text first
- "API key error": Check key and account balance
- Hotkey not working: Try running as administrator

FEATURES:
- Completely standalone (no config files needed)
- Settings saved automatically when you configure them
- Works in Word, browsers, email, and any text field!

NOTE: The application saves your API key and settings automatically 
when you use "Save & Test". A config.ini file will be created next 
to the executable for your custom settings.
"""
    
    with open(dist_folder / "README.txt", "w", encoding="utf-8") as f:
        f.write(readme_text)
    print("✓ Created README")
    
    # Create ZIP file
    zip_name = f"InstantGrammar_v1.0_{timestamp}.zip"
    with zipfile.ZipFile(zip_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for file_path in dist_folder.rglob('*'):
            if file_path.is_file():
                zipf.write(file_path, file_path.name)
    
    # Get file info
    exe_size = exe_path.stat().st_size / (1024*1024)
    
    print(f"\n🎉 Distribution created successfully!")
    print(f"📁 Folder: {dist_folder}")
    print(f"📦 ZIP file: {zip_name}")
    print(f"📏 Executable size: {exe_size:.1f} MB")
    print(f"\nPackage contains:")
    print("   • InstantGrammar.exe (standalone - no config file needed!)")
    print("   • README.txt")
    print(f"\n✅ Ready to share: {zip_name}")
    
    return True

if __name__ == "__main__":
    print("Instant Grammar - Simple Distribution Creator")
    print("=" * 45)
    
    if create_simple_distribution():
        print("\n🚀 Success! Your package is ready to share!")
    else:
        print("\n❌ Failed to create distribution")
    
    input("Press Enter to exit...")