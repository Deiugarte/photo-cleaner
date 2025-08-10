#!/usr/bin/env python3
"""
Local build script for Photo Cleaner

This script builds the Photo Cleaner executable locally using PyInstaller.
It runs tests first to ensure everything is working before building.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
import platform


def run_command(command, description):
    """Run a command and handle errors."""
    print(f"\n{'='*60}")
    print(f"🔧 {description}")
    print(f"{'='*60}")
    print(f"Running: {' '.join(command)}")
    
    result = subprocess.run(command, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"❌ Error: {description} failed!")
        print("STDOUT:", result.stdout)
        print("STDERR:", result.stderr)
        return False
    else:
        print(f"✅ {description} completed successfully!")
        if result.stdout:
            print("Output:", result.stdout.strip())
        return True


def install_dependencies():
    """Install required dependencies."""
    print("📦 Installing dependencies...")
    
    # Install PyInstaller if not present
    try:
        import PyInstaller
        print("✅ PyInstaller already installed")
    except ImportError:
        if not run_command([sys.executable, "-m", "pip", "install", "pyinstaller"], 
                          "Installing PyInstaller"):
            return False
    
    # Install pytest if requirements.txt exists
    requirements_file = Path("requirements.txt")
    if requirements_file.exists():
        if not run_command([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                          "Installing test dependencies"):
            return False
    
    return True


def run_tests():
    """Run the test suite."""
    print("\n🧪 Running tests before building...")
    
    # Try pytest first, then fallback to unittest
    if not run_command([sys.executable, "-m", "pytest", "test_photo_cleaner.py", "-v"], 
                      "Running tests with pytest"):
        print("⚠️  Pytest failed, trying unittest...")
        if not run_command([sys.executable, "test_photo_cleaner.py"], 
                          "Running tests with unittest"):
            return False
    
    return True


def build_executable():
    """Build the executable using PyInstaller."""
    print("\n🏗️  Building executable...")
    
    # Create dist directory
    dist_dir = Path("dist")
    if dist_dir.exists():
        print(f"🗑️  Cleaning existing dist directory...")
        shutil.rmtree(dist_dir)
    
    dist_dir.mkdir()
    
    # Determine the executable name based on platform
    system = platform.system().lower()
    if system == "windows":
        exe_name = "photo-cleaner-windows.exe"
    elif system == "darwin":  # macOS
        exe_name = "photo-cleaner-macos"
    else:  # Linux and others
        exe_name = "photo-cleaner-linux"
    
    # Build with PyInstaller
    pyinstaller_cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--name", exe_name.replace(".exe", ""),  # PyInstaller adds .exe automatically on Windows
        "--distpath", str(dist_dir),
        "photo_cleaner.py"
    ]
    
    if not run_command(pyinstaller_cmd, "Building executable with PyInstaller"):
        return False, None
    
    # Find the built executable
    built_exe = None
    for file in dist_dir.glob("*"):
        if file.is_file() and (file.name.startswith("photo-cleaner") or file.suffix == ".exe"):
            built_exe = file
            break
    
    if not built_exe:
        print("❌ Could not find built executable!")
        return False, None
    
    # Rename if necessary to match our naming convention
    final_exe = dist_dir / exe_name
    if built_exe != final_exe:
        built_exe.rename(final_exe)
        built_exe = final_exe
    
    print(f"✅ Executable built successfully: {built_exe}")
    print(f"📁 Size: {built_exe.stat().st_size / 1024 / 1024:.1f} MB")
    
    return True, built_exe


def test_executable(exe_path):
    """Test the built executable."""
    print(f"\n🧪 Testing executable: {exe_path}")
    
    # Test help command
    if not run_command([str(exe_path), "--help"], "Testing executable help"):
        return False
    
    print("✅ Executable test passed!")
    return True


def main():
    """Main build process."""
    print("🚀 Photo Cleaner Build Script")
    print("=" * 60)
    
    # Check if we're in the right directory
    if not Path("photo_cleaner.py").exists():
        print("❌ Error: photo_cleaner.py not found!")
        print("Please run this script from the project root directory.")
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Failed to install dependencies!")
        sys.exit(1)
    
    # Run tests
    if not run_tests():
        print("❌ Tests failed! Build aborted.")
        sys.exit(1)
    
    # Build executable
    success, exe_path = build_executable()
    if not success:
        print("❌ Build failed!")
        sys.exit(1)
    
    # Test executable
    if not test_executable(exe_path):
        print("❌ Executable test failed!")
        sys.exit(1)
    
    # Success!
    print("\n" + "=" * 60)
    print("🎉 BUILD COMPLETED SUCCESSFULLY! 🎉")
    print("=" * 60)
    print(f"📁 Executable location: {exe_path}")
    print(f"💾 File size: {exe_path.stat().st_size / 1024 / 1024:.1f} MB")
    print("\nYou can now distribute this executable!")
    print("To test it:")
    print(f"  {exe_path} --help")
    print(f"  {exe_path} /path/to/photos --dry-run")


if __name__ == "__main__":
    main()
