#!/usr/bin/env python3
"""
Photo Cleaner Demo

Demonstrates all three user interfaces for the Photo Cleaner.
Creates a demo folder and shows how each interface works.

Usage:
    python demo_interfaces.py
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path
import subprocess
import time


def create_demo_folder():
    """Create a demo folder with test photo files."""
    print("📁 Creating demo photo folder...")
    
    demo_dir = Path("demo_photos_ui")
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
        "sunset.raf",      # Will be deleted (no JPEG)
        "landscape.RAF",   # Will be kept (has JPEG)
        "landscape.jpeg",
    ]
    
    for filename in test_files:
        file_path = demo_dir / filename
        # Create files with some content to make them realistic
        with open(file_path, 'wb') as f:
            f.write(b"fake photo data " * 1000)  # Make files a bit larger
    
    print(f"✅ Created {len(test_files)} demo files in '{demo_dir}'")
    
    # Show what should happen
    print("\n📊 Expected results:")
    print("   Files that will be kept (have JPEG counterparts):")
    print("   • IMG_002.RAW (has IMG_002.jpg)")
    print("   • IMG_004.RAF (has IMG_004.JPEG)")
    print("   • vacation_001.RAW (has VACATION_001.jpg)")
    print("   • landscape.RAF (has landscape.jpeg)")
    print()
    print("   Files that will be deleted (orphaned RAW files):")
    print("   • IMG_001.RAW")
    print("   • IMG_003.raf")
    print("   • IMG_005.raw")
    print("   • sunset.raf")
    print(f"\n   Total: 4 orphaned RAW files should be found")
    
    return demo_dir


def demo_command_line(demo_dir):
    """Demonstrate the command line interface."""
    print("\n" + "="*60)
    print("🖥️  COMMAND LINE INTERFACE DEMO")
    print("="*60)
    
    print("1. Running dry-run scan...")
    result = subprocess.run([
        sys.executable, "photo_cleaner.py", str(demo_dir), "--dry-run"
    ], capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ Command line interface working!")
        print("Output:")
        print(result.stdout)
    else:
        print("❌ Error in command line interface:")
        print(result.stderr)


def demo_interactive():
    """Show information about the interactive interface."""
    print("\n" + "="*60)
    print("🔄 INTERACTIVE TERMINAL INTERFACE")
    print("="*60)
    
    print("To try the interactive interface, run:")
    print(f"   python photo_cleaner_interactive.py")
    print()
    print("Features:")
    print("• Menu-driven interface")
    print("• Step-by-step guidance")
    print("• Built-in help system")
    print("• Safe dry-run mode by default")
    print("• Detailed file information")
    
    choice = input("\nWould you like to start the interactive interface now? (y/N): ")
    if choice.lower() in ['y', 'yes']:
        print("Starting interactive interface...")
        subprocess.run([sys.executable, "photo_cleaner_interactive.py"])


def demo_web_gui():
    """Show information about the web GUI."""
    print("\n" + "="*60)
    print("🌐 WEB GUI INTERFACE")
    print("="*60)
    
    print("The web interface provides:")
    print("• Modern browser-based UI")
    print("• Easy folder selection")
    print("• Visual file list with sizes")
    print("• One-click operations")
    print("• Works on any device")
    
    choice = input("\nWould you like to start the web interface? (y/N): ")
    if choice.lower() in ['y', 'yes']:
        print("\nStarting web server...")
        print("📱 Open your browser and go to: http://localhost:5000")
        print("🛑 Press Ctrl+C to stop the server when done")
        print(f"📁 Use this demo folder path: {Path('demo_photos_ui').absolute()}")
        
        try:
            subprocess.run([sys.executable, "photo_cleaner_web.py"])
        except KeyboardInterrupt:
            print("\n✅ Web server stopped.")


def cleanup_demo(demo_dir):
    """Clean up the demo folder."""
    choice = input(f"\nClean up demo folder '{demo_dir}'? (Y/n): ")
    if choice.lower() not in ['n', 'no']:
        shutil.rmtree(demo_dir)
        print(f"✅ Cleaned up '{demo_dir}'")
    else:
        print(f"📁 Demo folder '{demo_dir}' left for manual testing")


def main():
    """Main demo function."""
    print("🎯 PHOTO CLEANER - INTERFACE DEMONSTRATIONS")
    print("=" * 60)
    print("This demo shows all three user interfaces available:")
    print("1. Command Line Interface (CLI)")
    print("2. Interactive Terminal Interface")
    print("3. Web GUI Interface")
    print()
    
    # Create demo folder
    demo_dir = create_demo_folder()
    
    try:
        # Demo command line
        demo_command_line(demo_dir)
        
        # Demo interactive
        demo_interactive()
        
        # Demo web GUI
        demo_web_gui()
        
        print("\n" + "="*60)
        print("🎉 DEMO COMPLETE!")
        print("="*60)
        print("You've seen all three interfaces. Choose the one that works best for you:")
        print()
        print("• Command Line: Best for automation and advanced users")
        print("• Interactive Terminal: Best for step-by-step guidance")
        print("• Web GUI: Best for visual interface and ease of use")
        print()
        print("All interfaces use the same core functionality and safety features.")
        
    finally:
        # Cleanup
        cleanup_demo(demo_dir)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Demo interrupted. Goodbye!")
        # Clean up if demo folder exists
        demo_dir = Path("demo_photos_ui")
        if demo_dir.exists():
            shutil.rmtree(demo_dir)
            print(f"🧹 Cleaned up '{demo_dir}'")
        sys.exit(0)
