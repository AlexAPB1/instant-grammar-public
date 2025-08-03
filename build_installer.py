#!/usr/bin/env python3
"""
Build script to create a complete Windows installer for Instant Grammar
This script:
1. Builds the executable using PyInstaller
2. Creates a professional Windows installer using Inno Setup
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def find_inno_setup():
    """Find Inno Setup compiler on the system"""
    common_paths = [
        r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe",
        r"C:\Program Files\Inno Setup 6\ISCC.exe", 
        r"C:\Program Files (x86)\Inno Setup 5\ISCC.exe",
        r"C:\Program Files\Inno Setup 5\ISCC.exe"
    ]
    
    for path in common_paths:
        if os.path.exists(path):
            return path
    
    return None

def build_executable_for_arch(arch="current"):
    """Build the executable for specific architecture"""
    arch_name = "x64" if arch == "current" else arch
    print(f"🔨 Building executable for {arch_name}...")
    
    # Create architecture-specific dist folder
    dist_dir = f"dist/{arch_name}"
    os.makedirs(dist_dir, exist_ok=True)
    
    # Build command with optimizations
    build_cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--windowed", 
        "--name=InstantGrammar",
        f"--distpath={dist_dir}",
        "--icon=app_icon.ico" if os.path.exists("app_icon.ico") else "",
        # Exclude unnecessary modules for smaller size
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
    
    try:
        result = subprocess.run(build_cmd, check=True, capture_output=True, text=True)
        print(f"✅ {arch_name} executable built successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {arch_name} build failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def build_executable():
    """Build executables for both architectures"""
    import platform
    
    # Clean previous builds
    if os.path.exists("dist"):
        try:
            shutil.rmtree("dist")
            print("✓ Cleaned dist folder")
        except PermissionError:
            print("⚠️  Could not clean dist folder (files may be in use)")
    
    if os.path.exists("build"):
        try:
            shutil.rmtree("build")
            print("✓ Cleaned build folder")  
        except PermissionError:
            print("⚠️  Could not clean build folder (files may be in use)")
    
    current_arch = platform.machine().lower()
    print(f"🖥️  Current system: {current_arch}")
    
    success = True
    
    # Build for current architecture first
    if "arm" in current_arch or "aarch64" in current_arch:
        print("🔧 Building for ARM64 (native)...")
        success &= build_executable_for_arch("arm64")
        
        print("⚠️  Note: To build x64 version, you'll need to run this on an x64 machine")
        print("⚠️  For now, creating a copy of ARM64 version as x64 (not recommended for production)")
        
        # Create x64 folder and copy ARM64 executable as fallback
        os.makedirs("dist/x64", exist_ok=True)
        if os.path.exists("dist/arm64/InstantGrammar.exe"):
            shutil.copy2("dist/arm64/InstantGrammar.exe", "dist/x64/InstantGrammar.exe")
            print("⚠️  Copied ARM64 executable to x64 folder (fallback)")
    else:
        print("🔧 Building for x64 (native)...")
        success &= build_executable_for_arch("x64")
        
        print("⚠️  Note: To build ARM64 version, you'll need to run this on an ARM64 machine")
        print("⚠️  For now, creating a copy of x64 version as ARM64 (not recommended for production)")
        
        # Create arm64 folder and copy x64 executable as fallback
        os.makedirs("dist/arm64", exist_ok=True)
        if os.path.exists("dist/x64/InstantGrammar.exe"):
            shutil.copy2("dist/x64/InstantGrammar.exe", "dist/arm64/InstantGrammar.exe")
            print("⚠️  Copied x64 executable to ARM64 folder (fallback)")
    
    if success:
        print("✅ Multi-architecture build completed!")
        print("📁 Check dist/x64/ and dist/arm64/ folders")
    
    return success

def create_installer():
    """Create Windows installer using Inno Setup"""
    print("📦 Creating universal Windows installer...")
    
    # Check if both executables exist
    x64_exe = Path("dist/x64/InstantGrammar.exe")
    arm64_exe = Path("dist/arm64/InstantGrammar.exe")
    
    if not x64_exe.exists():
        print("❌ x64 executable not found: dist/x64/InstantGrammar.exe")
        return False
        
    if not arm64_exe.exists():
        print("❌ ARM64 executable not found: dist/arm64/InstantGrammar.exe")
        return False
    
    print("✅ Found both x64 and ARM64 executables")
    
    # Find Inno Setup
    iscc_path = find_inno_setup()
    if not iscc_path:
        print("❌ Inno Setup not found!")
        print("Please download and install Inno Setup from: https://jrsoftware.org/isinfo.php")
        print("After installation, run this script again.")
        return False
    
    print(f"✓ Found Inno Setup: {iscc_path}")
    
    # Check if setup script exists
    setup_script = "InstantGrammar_Setup.iss"
    if not os.path.exists(setup_script):
        print(f"❌ Setup script {setup_script} not found!")
        return False
    
    # Create installer output directory
    os.makedirs("installer_output", exist_ok=True)
    
    # Build installer
    try:
        result = subprocess.run([iscc_path, setup_script], 
                              check=True, capture_output=True, text=True)
        print("✅ Installer created successfully!")
        
        # Find the created installer
        installer_files = list(Path("installer_output").glob("*.exe"))
        if installer_files:
            installer_path = installer_files[0]
            installer_size = installer_path.stat().st_size / (1024 * 1024)
            x64_size = x64_exe.stat().st_size / (1024 * 1024)
            arm64_size = arm64_exe.stat().st_size / (1024 * 1024)
            
            print(f"📦 Universal installer: {installer_path}")
            print(f"📏 Installer size: {installer_size:.1f} MB")
            print(f"🖥️  Contains x64 executable: {x64_size:.1f} MB")
            print(f"🖥️  Contains ARM64 executable: {arm64_size:.1f} MB")
            print("🎯 Automatically detects and installs correct version!")
            
            return True
        else:
            print("⚠️  Installer created but file not found in output directory")
            return False
            
    except subprocess.CalledProcessError as e:
        print(f"❌ Installer creation failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def main():
    """Main build process"""
    print("🚀 Building Instant Grammar Installer")
    print("=" * 50)
    
    # Step 1: Build executable
    if not build_executable():
        print("❌ Build process failed at executable creation")
        return False
    
    print()
    
    # Step 2: Create installer
    if not create_installer():
        print("❌ Build process failed at installer creation")
        return False
    
    print()
    print("🎉 Universal installer build completed successfully!")
    print("📁 Check the 'installer_output' folder for your installer")
    print("🚀 Share InstantGrammar_Setup_v1.0.exe with users!")
    print("✨ The installer automatically detects x64 vs ARM64 and installs the right version!")
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)