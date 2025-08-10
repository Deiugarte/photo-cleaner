#!/usr/bin/env python3
"""
Test runner script for Photo Cleaner

This script demonstrates different ways to run the tests and provides
a simple interface for testing the photo cleaner functionality.
"""

import sys
import subprocess
import tempfile
import shutil
from pathlib import Path


def run_unit_tests():
    """Run the unit tests using different methods."""
    print("=" * 60)
    print("Running Photo Cleaner Unit Tests")
    print("=" * 60)
    
    print("\n1. Running tests with pytest...")
    try:
        result = subprocess.run([sys.executable, "-m", "pytest", "test_photo_cleaner.py", "-v"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ All pytest tests passed!")
        else:
            print("❌ Some pytest tests failed:")
            print(result.stdout)
            print(result.stderr)
    except FileNotFoundError:
        print("⚠️  pytest not found, skipping pytest run")
    
    print("\n2. Running tests with unittest...")
    result = subprocess.run([sys.executable, "test_photo_cleaner.py"], 
                          capture_output=True, text=True)
    if result.returncode == 0:
        print("✅ All unittest tests passed!")
    else:
        print("❌ Some unittest tests failed:")
        print(result.stdout)
        print(result.stderr)


def create_demo_folder():
    """Create a demo folder with test files to demonstrate the script."""
    print("\n" + "=" * 60)
    print("Creating Demo Folder")
    print("=" * 60)
    
    demo_dir = Path("demo_photos")
    if demo_dir.exists():
        shutil.rmtree(demo_dir)
    
    demo_dir.mkdir()
    
    # Create test files
    test_files = [
        "IMG_001.RAW",     # Will be deleted (no JPEG)
        "IMG_002.RAW",     # Will be kept (has JPEG)
        "IMG_002.jpg",
        "IMG_003.raf",     # Will be deleted (no JPEG)
        "IMG_004.RAF",     # Will be kept (has JPEG)
        "IMG_004.JPEG",
        "IMG_005.raw",     # Will be deleted (no JPEG)
        "vacation_001.RAW", # Will be kept (has JPEG with different case)
        "VACATION_001.jpg",
    ]
    
    for filename in test_files:
        (demo_dir / filename).touch()
    
    print(f"Created demo folder '{demo_dir}' with the following files:")
    for file in sorted(demo_dir.iterdir()):
        print(f"  - {file.name}")
    
    print(f"\nTo test the script:")
    print(f"  python photo_cleaner.py {demo_dir} --dry-run")
    print(f"  python photo_cleaner.py {demo_dir}")
    
    return demo_dir


def cleanup_demo_folder():
    """Clean up the demo folder."""
    demo_dir = Path("demo_photos")
    if demo_dir.exists():
        shutil.rmtree(demo_dir)
        print(f"\n✅ Cleaned up demo folder '{demo_dir}'")


def main():
    """Main function to run tests and create demo."""
    print("Photo Cleaner Test Runner")
    print("========================")
    
    # Run unit tests
    run_unit_tests()
    
    # Ask user if they want to create a demo
    while True:
        choice = input("\nWould you like to create a demo folder to test the script? (y/n): ").lower()
        if choice in ['y', 'yes']:
            demo_dir = create_demo_folder()
            
            # Ask if user wants to run a demo
            demo_choice = input("\nRun a dry-run demo now? (y/n): ").lower()
            if demo_choice in ['y', 'yes']:
                print(f"\nRunning: python photo_cleaner.py {demo_dir} --dry-run")
                subprocess.run([sys.executable, "photo_cleaner.py", str(demo_dir), "--dry-run"])
            
            # Ask about cleanup
            cleanup_choice = input("\nClean up demo folder? (y/n): ").lower()
            if cleanup_choice in ['y', 'yes']:
                cleanup_demo_folder()
            else:
                print(f"Demo folder '{demo_dir}' left for manual testing.")
            break
        elif choice in ['n', 'no']:
            break
        else:
            print("Please enter 'y' or 'n'")
    
    print("\n✅ Test runner completed!")


if __name__ == "__main__":
    main()
