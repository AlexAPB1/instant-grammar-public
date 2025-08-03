#!/usr/bin/env python3
"""
Cross-platform build helper for Instant Grammar
This script helps you build for different architectures across multiple machines
"""

import os
import sys
import subprocess
import shutil
import platform
from pathlib import Path

def build_for_specific_arch(target_arch):
    """Build executable for a specific architecture"""
    print(f"🔨 Building Instant Grammar for {target_arch}...")
    print("=" * 50)
    
    current_arch = platform.machine().lower()
    print(f"🖥️  Current system: {current_arch}")
    
    if target_arch == "arm64" and "arm" not in current_arch and "aarch64" not in current_arch:
        print("⚠️  WARNING: Building ARM64 on non-ARM system")
        print("⚠️  This may not work properly. Consider building on an ARM64 machine.")
        print()
    elif target_arch == "x64" and ("arm" in current_arch or "aarch64" in current_arch):
        print("⚠️  WARNING: Building x64 on ARM system")  
        print("⚠️  This may not work properly. Consider building on an x64 machine.")
        print()
    
    # Create architecture-specific dist folder
    dist_dir = f"dist/{target_arch}"
    os.makedirs(dist_dir, exist_ok=True)
    
    # Clean build folder
    if os.path.exists("build"):
        try:
            shutil.rmtree("build")
            print("✓ Cleaned build folder")
        except PermissionError:
            print("⚠️  Could not clean build folder (files may be in use)")
    
    # Build command
    build_cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--windowed",
        "--name=InstantGrammar", 
        f"--distpath={dist_dir}",
        "--icon=app_icon.ico" if os.path.exists("app_icon.ico") else "",
        # Exclude unnecessary modules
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
        "--exclude-module=IPython",
        "--exclude-module=notebook",
        "--exclude-module=seaborn",
        "--exclude-module=plotly",
        "--exclude-module=bokeh",
        "instant_grammar.py"
    ]
    
    # Remove empty icon parameter
    build_cmd = [arg for arg in build_cmd if arg]
    
    print(f"🚀 Starting {target_arch} build...")
    try:
        result = subprocess.run(build_cmd, check=True, capture_output=True, text=True)
        
        # Check if executable was created
        exe_path = Path(f"{dist_dir}/InstantGrammar.exe")
        if exe_path.exists():
            exe_size = exe_path.stat().st_size / (1024 * 1024)
            print(f"✅ {target_arch} executable built successfully!")
            print(f"📁 Location: {exe_path}")
            print(f"📏 Size: {exe_size:.1f} MB")
            return True
        else:
            print(f"❌ Executable not found at {exe_path}")
            return False
            
    except subprocess.CalledProcessError as e:
        print(f"❌ {target_arch} build failed: {e}")
        if e.stderr:
            print(f"Error output: {e.stderr}")
        return False

def main():
    """Main build process"""
    if len(sys.argv) != 2 or sys.argv[1] not in ["x64", "arm64"]:
        print("🚀 Cross-Platform Build Tool for Instant Grammar")
        print("=" * 50)
        print("Usage: python build_cross_platform.py <architecture>")
        print("  x64    - Build for 64-bit Intel/AMD processors")
        print("  arm64  - Build for ARM64 processors (Surface Pro X, M1 Macs with Windows)")
        print()
        print("Examples:")
        print("  python build_cross_platform.py x64")
        print("  python build_cross_platform.py arm64")
        print()
        print("💡 Tip: Build each architecture on its native platform for best results")
        return False
    
    target_arch = sys.argv[1]
    success = build_for_specific_arch(target_arch)
    
    if success:
        print()
        print("🎉 Build completed successfully!")
        print(f"📁 Find your executable in: dist/{target_arch}/")
        print()
        print("📦 To create a universal installer:")
        print("1. Build both x64 and arm64 versions")
        print("2. Run: python build_installer.py")
        print("3. The installer will include both versions")
    else:
        print("❌ Build failed!")
    
    return success

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)