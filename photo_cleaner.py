#!/usr/bin/env python3
"""
Photo Cleaner Script

This script reads a folder containing photos and deletes .RAW and .RAF files 
that don't have an associated JPEG or JPG file.

Usage:
    python photo_cleaner.py <folder_path> [--dry-run]
"""

import os
import sys
import argparse
from pathlib import Path
from typing import Set, List


class PhotoCleaner:
    """A class to handle cleaning of RAW files without corresponding JPEG files."""
    
    def __init__(self, folder_path: str, dry_run: bool = False):
        self.folder_path = Path(folder_path)
        self.dry_run = dry_run
        self.raw_extensions = {'.raw', '.raf'}
        self.jpeg_extensions = {'.jpg', '.jpeg'}
        
    def get_base_name(self, file_path: Path) -> str:
        """Get the base name of a file without extension."""
        return file_path.stem
    
    def find_files_by_extensions(self, extensions: Set[str]) -> List[Path]:
        """Find all files with specified extensions in the folder."""
        files = []
        seen_files = set()  # Track files to avoid duplicates on case-insensitive filesystems
        
        for ext in extensions:
            # Search for both lowercase and uppercase extensions
            for pattern in [f"*{ext}", f"*{ext.upper()}"]:
                for file_path in self.folder_path.glob(pattern):
                    # Use resolved path to handle case-insensitive filesystems
                    resolved_path = file_path.resolve()
                    if resolved_path not in seen_files:
                        seen_files.add(resolved_path)
                        files.append(file_path)
        return files
    
    def get_jpeg_base_names(self) -> Set[str]:
        """Get base names of all JPEG files in the folder."""
        jpeg_files = self.find_files_by_extensions(self.jpeg_extensions)
        return {self.get_base_name(f).lower() for f in jpeg_files}
    
    def get_raw_files_to_delete(self) -> List[Path]:
        """Get list of RAW files that don't have corresponding JPEG files."""
        jpeg_base_names = self.get_jpeg_base_names()
        raw_files = self.find_files_by_extensions(self.raw_extensions)
        
        files_to_delete = []
        for raw_file in raw_files:
            base_name = self.get_base_name(raw_file).lower()
            if base_name not in jpeg_base_names:
                files_to_delete.append(raw_file)
        
        return files_to_delete
    
    def clean_photos(self) -> None:
        """Main method to clean photos."""
        if not self.folder_path.exists():
            print(f"Error: Folder '{self.folder_path}' does not exist.")
            return
        
        if not self.folder_path.is_dir():
            print(f"Error: '{self.folder_path}' is not a directory.")
            return
        
        files_to_delete = self.get_raw_files_to_delete()
        
        if not files_to_delete:
            print("No RAW/RAF files found that lack corresponding JPEG files.")
            return
        
        print(f"Found {len(files_to_delete)} RAW/RAF files without corresponding JPEG files:")
        
        for file_path in files_to_delete:
            print(f"  - {file_path.name}")
        
        if self.dry_run:
            print("\nDRY RUN: No files were actually deleted.")
            return
        
        # Ask for confirmation
        response = input(f"\nDo you want to delete these {len(files_to_delete)} files? (y/N): ")
        if response.lower() not in ['y', 'yes']:
            print("Operation cancelled.")
            return
        
        # Delete files
        deleted_count = 0
        for file_path in files_to_delete:
            try:
                file_path.unlink()
                print(f"Deleted: {file_path.name}")
                deleted_count += 1
            except OSError as e:
                print(f"Error deleting {file_path.name}: {e}")
        
        print(f"\nSuccessfully deleted {deleted_count} out of {len(files_to_delete)} files.")


def main():
    """Main function to handle command line arguments and run the cleaner."""
    parser = argparse.ArgumentParser(
        description="Delete RAW/RAF files that don't have corresponding JPEG files"
    )
    parser.add_argument(
        "folder_path",
        help="Path to the folder containing photos"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview what would be deleted without actually deleting files"
    )
    
    args = parser.parse_args()
    
    cleaner = PhotoCleaner(args.folder_path, args.dry_run)
    cleaner.clean_photos()


if __name__ == "__main__":
    main()
