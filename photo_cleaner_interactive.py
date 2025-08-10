#!/usr/bin/env python3
"""
Photo Cleaner Interactive Terminal UI

A simple terminal-based interactive interface for the Photo Cleaner script.
Provides a menu-driven interface with file preview and confirmation.

Usage:
    python photo_cleaner_interactive.py
"""

import os
import sys
from pathlib import Path
from typing import List

# Import the PhotoCleaner class from the main module
try:
    from photo_cleaner import PhotoCleaner
except ImportError:
    # If we can't import, add current directory to path
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from photo_cleaner import PhotoCleaner


class InteractivePhotoCleaner:
    """Interactive terminal interface for Photo Cleaner."""
    
    def __init__(self):
        self.folder_path = None
        self.cleaner = None
        self.files_to_delete = []
        self.dry_run = True  # Default to dry run mode
    
    def print_header(self):
        """Print the application header."""
        print("\n" + "=" * 60)
        print("📸 PHOTO CLEANER - Interactive Terminal Interface")
        print("=" * 60)
        print("This tool helps you clean up orphaned RAW/RAF files")
        print("that don't have corresponding JPEG/JPG files.")
        print("=" * 60)
    
    def print_menu(self):
        """Print the main menu."""
        print(f"\n🗂️  Current folder: {self.folder_path or 'Not selected'}")
        print(f"🔧 Mode: {'DRY RUN (preview only)' if self.dry_run else 'DELETION MODE'}")
        if self.files_to_delete:
            print(f"📋 Files found: {len(self.files_to_delete)} orphaned RAW files")
        print("\nMAIN MENU:")
        print("1. Select folder")
        print("2. Toggle dry run mode")
        print("3. Scan for orphaned files")
        print("4. Show file list")
        print("5. Clean files")
        print("6. Help")
        print("0. Exit")
        print("-" * 40)
    
    def get_user_choice(self):
        """Get user's menu choice."""
        try:
            choice = input("Enter your choice (0-6): ").strip()
            return choice
        except (EOFError, KeyboardInterrupt):
            return "0"
    
    def select_folder(self):
        """Let user select a folder."""
        print("\n📁 FOLDER SELECTION")
        print("-" * 20)
        print("Enter the full path to your photo folder.")
        print("Example: /Users/username/Pictures/Photos")
        print("Or press Enter to use current directory")
        
        while True:
            try:
                folder_input = input("\nFolder path: ").strip()
                
                if not folder_input:
                    folder_path = os.getcwd()
                else:
                    folder_path = os.path.expanduser(folder_input)
                
                if not os.path.exists(folder_path):
                    print(f"❌ Error: Folder '{folder_path}' does not exist.")
                    print("Please try again.")
                    continue
                
                if not os.path.isdir(folder_path):
                    print(f"❌ Error: '{folder_path}' is not a directory.")
                    print("Please try again.")
                    continue
                
                self.folder_path = folder_path
                print(f"✅ Folder selected: {folder_path}")
                
                # Clear previous scan results
                self.files_to_delete = []
                self.cleaner = None
                
                return True
                
            except (EOFError, KeyboardInterrupt):
                print("\n❌ Cancelled.")
                return False
    
    def toggle_dry_run(self):
        """Toggle dry run mode."""
        self.dry_run = not self.dry_run
        mode = "DRY RUN (preview only)" if self.dry_run else "DELETION MODE"
        print(f"\n🔧 Mode changed to: {mode}")
        
        if not self.dry_run:
            print("⚠️  WARNING: Deletion mode is now ACTIVE!")
            print("   Files will be permanently deleted when you run 'Clean files'")
    
    def scan_files(self):
        """Scan for orphaned files."""
        if not self.folder_path:
            print("\n❌ Please select a folder first.")
            return False
        
        print(f"\n🔍 SCANNING FOLDER")
        print("-" * 20)
        print(f"Scanning: {self.folder_path}")
        print("Looking for orphaned RAW/RAF files...")
        
        try:
            self.cleaner = PhotoCleaner(self.folder_path, dry_run=True)
            self.files_to_delete = self.cleaner.get_raw_files_to_delete()
            
            if not self.files_to_delete:
                print("✅ No orphaned RAW files found!")
                print("   All RAW files have corresponding JPEG files.")
                return True
            
            count = len(self.files_to_delete)
            print(f"📋 Found {count} orphaned RAW files")
            print("   (RAW files without corresponding JPEG files)")
            
            # Show first few files as preview
            if count <= 5:
                print("\nFiles found:")
                for file_path in self.files_to_delete:
                    rel_path = self._get_relative_path(file_path)
                    size_mb = file_path.stat().st_size / (1024 * 1024)
                    print(f"  • {rel_path} ({size_mb:.1f} MB)")
            else:
                print(f"\nFirst 5 files (out of {count}):")
                for file_path in self.files_to_delete[:5]:
                    rel_path = self._get_relative_path(file_path)
                    size_mb = file_path.stat().st_size / (1024 * 1024)
                    print(f"  • {rel_path} ({size_mb:.1f} MB)")
                print(f"  ... and {count - 5} more files")
            
            print(f"\nUse 'Show file list' to see all files.")
            return True
            
        except Exception as e:
            print(f"❌ Error during scan: {e}")
            return False
    
    def show_file_list(self):
        """Show the complete list of files to be deleted."""
        if not self.files_to_delete:
            print("\n📋 No files found. Please scan a folder first.")
            return
        
        count = len(self.files_to_delete)
        print(f"\n📋 COMPLETE FILE LIST ({count} files)")
        print("-" * 40)
        
        total_size = 0
        for i, file_path in enumerate(self.files_to_delete, 1):
            rel_path = self._get_relative_path(file_path)
            size_mb = file_path.stat().st_size / (1024 * 1024)
            total_size += size_mb
            print(f"{i:3d}. {rel_path} ({size_mb:.1f} MB)")
        
        print("-" * 40)
        print(f"Total: {count} files, {total_size:.1f} MB")
        
        # Pagination for large lists
        if count > 20:
            input("\nPress Enter to continue...")
    
    def clean_files(self):
        """Clean (delete or preview) the files."""
        if not self.files_to_delete:
            print("\n❌ No files to clean. Please scan a folder first.")
            return
        
        count = len(self.files_to_delete)
        total_size = sum(f.stat().st_size for f in self.files_to_delete) / (1024 * 1024)
        
        if self.dry_run:
            print(f"\n🔍 DRY RUN PREVIEW")
            print("-" * 20)
            print(f"Would delete {count} files ({total_size:.1f} MB)")
            print("No files will actually be deleted in dry run mode.")
            print("\nTo actually delete files:")
            print("1. Use 'Toggle dry run mode' to switch to deletion mode")
            print("2. Run 'Clean files' again")
        else:
            print(f"\n⚠️  DELETION CONFIRMATION")
            print("-" * 25)
            print(f"About to PERMANENTLY DELETE {count} files ({total_size:.1f} MB)")
            print("This action cannot be undone!")
            
            # Show a few files as reminder
            print(f"\nFiles to be deleted:")
            for file_path in self.files_to_delete[:3]:
                rel_path = self._get_relative_path(file_path)
                print(f"  • {rel_path}")
            if count > 3:
                print(f"  ... and {count - 3} more files")
            
            print(f"\nType 'DELETE' to confirm, or anything else to cancel:")
            
            try:
                confirmation = input("Confirmation: ").strip()
                
                if confirmation == "DELETE":
                    self._perform_deletion()
                else:
                    print("❌ Deletion cancelled.")
            
            except (EOFError, KeyboardInterrupt):
                print("\n❌ Deletion cancelled.")
    
    def _perform_deletion(self):
        """Perform the actual file deletion."""
        print(f"\n🗑️  DELETING FILES")
        print("-" * 16)
        
        deleted_count = 0
        errors = []
        
        for i, file_path in enumerate(self.files_to_delete, 1):
            rel_path = self._get_relative_path(file_path)
            print(f"Deleting {i}/{len(self.files_to_delete)}: {rel_path}", end="")
            
            try:
                file_path.unlink()
                print(" ✅")
                deleted_count += 1
            except OSError as e:
                print(f" ❌ ({e})")
                errors.append(f"{rel_path}: {e}")
        
        print("-" * 40)
        print(f"✅ Deletion complete!")
        print(f"   Successfully deleted: {deleted_count} files")
        
        if errors:
            print(f"   Errors: {len(errors)} files")
            print("\nErrors encountered:")
            for error in errors[:5]:  # Show first 5 errors
                print(f"  • {error}")
            if len(errors) > 5:
                print(f"  ... and {len(errors) - 5} more errors")
        
        # Clear the file list since files are deleted
        self.files_to_delete = []
    
    def _get_relative_path(self, file_path):
        """Get relative path for display."""
        try:
            return str(file_path.relative_to(Path(self.folder_path)))
        except ValueError:
            return str(file_path)
    
    def show_help(self):
        """Show help information."""
        print(f"\n❓ HELP & INFORMATION")
        print("-" * 20)
        print("📸 What this tool does:")
        print("   • Finds RAW (.raw, .raf) files in a folder")
        print("   • Checks if each RAW file has a corresponding JPEG (.jpg, .jpeg)")
        print("   • Lists RAW files that don't have JPEG counterparts")
        print("   • Optionally deletes these 'orphaned' RAW files")
        print()
        print("🔧 Modes:")
        print("   • DRY RUN: Shows what would be deleted (safe)")
        print("   • DELETION: Actually deletes files (permanent)")
        print()
        print("📋 Workflow:")
        print("   1. Select a folder containing your photos")
        print("   2. Scan to find orphaned RAW files")
        print("   3. Review the list of files")
        print("   4. Use dry run mode to preview")
        print("   5. Switch to deletion mode if you want to proceed")
        print("   6. Clean files to perform the action")
        print()
        print("⚠️  Safety tips:")
        print("   • Always run in dry run mode first")
        print("   • Double-check the file list before deleting")
        print("   • Make sure you have backups of important files")
        print("   • The tool only deletes RAW files, never JPEG files")
    
    def run(self):
        """Run the interactive interface."""
        self.print_header()
        
        while True:
            self.print_menu()
            choice = self.get_user_choice()
            
            if choice == "0":
                print("\n👋 Goodbye!")
                break
            elif choice == "1":
                self.select_folder()
            elif choice == "2":
                self.toggle_dry_run()
            elif choice == "3":
                self.scan_files()
            elif choice == "4":
                self.show_file_list()
            elif choice == "5":
                self.clean_files()
            elif choice == "6":
                self.show_help()
            else:
                print("\n❌ Invalid choice. Please enter a number from 0-6.")
            
            if choice != "0":
                input("\nPress Enter to continue...")


def main():
    """Main function to run the interactive interface."""
    try:
        app = InteractivePhotoCleaner()
        app.run()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
        sys.exit(0)


if __name__ == "__main__":
    main()
