#!/usr/bin/env python3
"""
Unit tests for the Photo Cleaner script.

This module contains comprehensive tests for the PhotoCleaner class,
including edge cases and error handling scenarios.
"""

import unittest
import tempfile
import shutil
from pathlib import Path
from unittest.mock import patch, MagicMock
import sys
import os

# Add the current directory to the path so we can import photo_cleaner
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from photo_cleaner import PhotoCleaner


class TestPhotoCleaner(unittest.TestCase):
    """Test cases for the PhotoCleaner class."""

    def setUp(self):
        """Set up test fixtures before each test method."""
        self.test_dir = tempfile.mkdtemp()
        self.test_path = Path(self.test_dir)
        
    def tearDown(self):
        """Clean up after each test method."""
        shutil.rmtree(self.test_dir)
    
    def create_test_file(self, filename: str) -> Path:
        """Helper method to create a test file."""
        file_path = self.test_path / filename
        file_path.touch()
        return file_path
    
    def test_get_base_name(self):
        """Test the get_base_name method."""
        cleaner = PhotoCleaner(self.test_dir)
        
        # Test various file extensions
        self.assertEqual(cleaner.get_base_name(Path("IMG_001.RAW")), "IMG_001")
        self.assertEqual(cleaner.get_base_name(Path("photo.jpg")), "photo")
        self.assertEqual(cleaner.get_base_name(Path("test.RAF")), "test")
        self.assertEqual(cleaner.get_base_name(Path("no_extension")), "no_extension")
    
    def test_find_files_by_extensions(self):
        """Test finding files by extensions."""
        # Create test files
        self.create_test_file("img1.raw")
        self.create_test_file("img2.RAW")
        self.create_test_file("img3.raf")
        self.create_test_file("img4.RAF")
        self.create_test_file("img5.jpg")
        self.create_test_file("img6.txt")
        
        cleaner = PhotoCleaner(self.test_dir)
        
        # Test finding RAW files
        raw_files = cleaner.find_files_by_extensions({'.raw', '.raf'})
        raw_names = {f.name for f in raw_files}
        
        # On case-sensitive systems, we expect all 4 files
        # On case-insensitive systems (Windows), the behavior might vary
        # but we should get at least the files we created
        self.assertTrue(len(raw_files) >= 4, 
                       f"Expected at least 4 RAW files, got {len(raw_files)}: {raw_names}")
        
        # Check that we have some form of the files we created
        expected_bases = {"img1", "img2", "img3", "img4"}
        found_bases = {f.stem.lower() for f in raw_files}
        self.assertTrue(expected_bases.issubset(found_bases),
                       f"Missing expected base names. Expected: {expected_bases}, Found: {found_bases}")
        
        # Test finding JPEG files
        jpeg_files = cleaner.find_files_by_extensions({'.jpg'})
        jpeg_names = {f.name for f in jpeg_files}
        expected_jpeg = {"img5.jpg"}
        self.assertTrue(expected_jpeg.issubset(jpeg_names),
                       f"Expected JPEG files not found. Expected: {expected_jpeg}, Found: {jpeg_names}")
    
    def test_get_jpeg_base_names(self):
        """Test getting base names of JPEG files."""
        # Create test files
        self.create_test_file("photo1.jpg")
        self.create_test_file("photo2.JPG")
        self.create_test_file("photo3.jpeg")
        self.create_test_file("photo4.JPEG")
        self.create_test_file("photo5.raw")  # Should be ignored
        
        cleaner = PhotoCleaner(self.test_dir)
        jpeg_base_names = cleaner.get_jpeg_base_names()
        
        expected = {"photo1", "photo2", "photo3", "photo4"}
        self.assertEqual(jpeg_base_names, expected)
    
    def test_get_raw_files_to_delete_with_matching_jpegs(self):
        """Test identifying RAW files when corresponding JPEGs exist."""
        # Create test files with matching pairs
        self.create_test_file("IMG_001.RAW")
        self.create_test_file("IMG_001.jpg")
        self.create_test_file("IMG_002.raf")
        self.create_test_file("IMG_002.JPEG")
        
        cleaner = PhotoCleaner(self.test_dir)
        files_to_delete = cleaner.get_raw_files_to_delete()
        
        # No files should be marked for deletion
        self.assertEqual(len(files_to_delete), 0)
    
    def test_get_raw_files_to_delete_without_matching_jpegs(self):
        """Test identifying RAW files when no corresponding JPEGs exist."""
        # Create RAW files without matching JPEGs
        self.create_test_file("IMG_001.RAW")
        self.create_test_file("IMG_002.raf")
        self.create_test_file("IMG_003.RAF")
        
        cleaner = PhotoCleaner(self.test_dir)
        files_to_delete = cleaner.get_raw_files_to_delete()
        
        # All RAW files should be marked for deletion
        expected_count = 3
        deleted_names = {f.name for f in files_to_delete}
        expected_names = {"IMG_001.RAW", "IMG_002.raf", "IMG_003.RAF"}
        
        # Debug info for cross-platform issues
        raw_files = cleaner.find_files_by_extensions(cleaner.raw_extensions)
        self.assertEqual(len(files_to_delete), expected_count,
                        f"Expected {expected_count} files to delete, got {len(files_to_delete)}. "
                        f"Raw files found: {[f.name for f in raw_files]}, "
                        f"Files to delete: {deleted_names}")
        self.assertEqual(deleted_names, expected_names)
    
    def test_get_raw_files_to_delete_mixed_scenario(self):
        """Test mixed scenario with some matching and some orphaned RAW files."""
        # Create mixed scenario
        self.create_test_file("IMG_001.RAW")  # Has JPEG
        self.create_test_file("IMG_001.jpg")
        self.create_test_file("IMG_002.raf")  # No JPEG - should be deleted
        self.create_test_file("IMG_003.RAF")  # Has JPEG
        self.create_test_file("IMG_003.jpeg")
        self.create_test_file("IMG_004.raw")  # No JPEG - should be deleted
        
        cleaner = PhotoCleaner(self.test_dir)
        
        # Debug: check what files are found
        raw_files = cleaner.find_files_by_extensions(cleaner.raw_extensions)
        jpeg_files = cleaner.find_files_by_extensions(cleaner.jpeg_extensions)
        jpeg_base_names = cleaner.get_jpeg_base_names()
        
        files_to_delete = cleaner.get_raw_files_to_delete()
        
        # Only orphaned files should be marked for deletion
        # IMG_002.raf and IMG_004.raw should be deleted (no matching JPEGs)
        # IMG_001.RAW and IMG_003.RAF should be kept (have matching JPEGs)
        expected_to_delete = {"IMG_002.raf", "IMG_004.raw"}
        deleted_names = {f.name for f in files_to_delete}
        
        # Use more flexible assertion for cross-platform compatibility
        self.assertEqual(len(files_to_delete), 2, 
                        f"Expected 2 files to delete, got {len(files_to_delete)}. "
                        f"Raw files found: {[f.name for f in raw_files]}, "
                        f"JPEG files found: {[f.name for f in jpeg_files]}, "
                        f"JPEG base names: {jpeg_base_names}, "
                        f"Files to delete: {deleted_names}")
        self.assertEqual(deleted_names, expected_to_delete)
    
    def test_clean_photos_nonexistent_folder(self):
        """Test handling of nonexistent folder."""
        nonexistent_path = Path("path/that/does/not/exist")
        cleaner = PhotoCleaner(str(nonexistent_path))
        
        with patch('builtins.print') as mock_print:
            cleaner.clean_photos()
            mock_print.assert_called_with(f"Error: Folder '{nonexistent_path}' does not exist.")
    
    def test_clean_photos_not_a_directory(self):
        """Test handling when path is not a directory."""
        # Create a file instead of directory
        test_file = self.create_test_file("not_a_directory.txt")
        
        cleaner = PhotoCleaner(str(test_file))
        
        with patch('builtins.print') as mock_print:
            cleaner.clean_photos()
            mock_print.assert_called_with(f"Error: '{test_file}' is not a directory.")
    
    def test_clean_photos_no_files_to_delete(self):
        """Test when no files need to be deleted."""
        # Create only matching pairs
        self.create_test_file("IMG_001.RAW")
        self.create_test_file("IMG_001.jpg")
        
        cleaner = PhotoCleaner(self.test_dir)
        
        with patch('builtins.print') as mock_print:
            cleaner.clean_photos()
            mock_print.assert_called_with("No RAW/RAF files found that lack corresponding JPEG files.")
    
    def test_clean_photos_dry_run(self):
        """Test dry run mode."""
        # Create files to be deleted
        self.create_test_file("IMG_001.RAW")
        self.create_test_file("IMG_002.raf")
        
        cleaner = PhotoCleaner(self.test_dir, dry_run=True)
        
        with patch('builtins.print') as mock_print:
            cleaner.clean_photos()
            
            # Check that dry run message was printed
            calls = [str(call) for call in mock_print.call_args_list]
            self.assertTrue(any("DRY RUN" in call for call in calls))
            
            # Files should still exist
            self.assertTrue((self.test_path / "IMG_001.RAW").exists())
            self.assertTrue((self.test_path / "IMG_002.raf").exists())
    
    def test_clean_photos_user_cancellation(self):
        """Test user cancelling the deletion."""
        # Create files to be deleted
        self.create_test_file("IMG_001.RAW")
        
        cleaner = PhotoCleaner(self.test_dir)
        
        with patch('builtins.input', return_value='n'), \
             patch('builtins.print') as mock_print:
            cleaner.clean_photos()
            
            # Check that cancellation message was printed
            calls = [str(call) for call in mock_print.call_args_list]
            self.assertTrue(any("Operation cancelled" in call for call in calls))
            
            # File should still exist
            self.assertTrue((self.test_path / "IMG_001.RAW").exists())
    
    def test_clean_photos_successful_deletion(self):
        """Test successful file deletion."""
        # Create files to be deleted
        raw_file1 = self.create_test_file("IMG_001.RAW")
        raw_file2 = self.create_test_file("IMG_002.raf")
        
        cleaner = PhotoCleaner(self.test_dir)
        
        with patch('builtins.input', return_value='y'), \
             patch('builtins.print') as mock_print:
            cleaner.clean_photos()
            
            # Check that success message was printed
            calls = [str(call) for call in mock_print.call_args_list]
            success_messages = [call for call in calls if "Successfully deleted" in call]
            self.assertTrue(len(success_messages) > 0, 
                           f"Expected success message not found. All calls: {calls}")
            
            # Files should be deleted
            self.assertFalse(raw_file1.exists(), f"File {raw_file1} should have been deleted")
            self.assertFalse(raw_file2.exists(), f"File {raw_file2} should have been deleted")
    
    def test_clean_photos_deletion_error(self):
        """Test handling of deletion errors."""
        # Create a file to be deleted
        raw_file = self.create_test_file("IMG_001.RAW")
        
        cleaner = PhotoCleaner(self.test_dir)
        
        with patch('builtins.input', return_value='y'), \
             patch('builtins.print') as mock_print, \
             patch.object(Path, 'unlink', side_effect=OSError("Permission denied")):
            
            cleaner.clean_photos()
            
            # Check that error message was printed
            calls = [str(call) for call in mock_print.call_args_list]
            self.assertTrue(any("Error deleting" in call and "Permission denied" in call for call in calls))
    
    def test_case_insensitive_matching(self):
        """Test that file matching is case insensitive."""
        # Create files with different cases
        self.create_test_file("IMG_001.RAW")
        self.create_test_file("img_001.jpg")  # Different case
        self.create_test_file("IMG_002.raf")
        self.create_test_file("IMG_002.JPEG")  # Different case
        
        cleaner = PhotoCleaner(self.test_dir)
        files_to_delete = cleaner.get_raw_files_to_delete()
        
        # Both RAW files should have matching JPEGs despite case differences
        self.assertEqual(len(files_to_delete), 0)


class TestMainFunction(unittest.TestCase):
    """Test cases for the main function and command line interface."""
    
    def test_main_function_help(self):
        """Test that the main function can display help without errors."""
        with patch('sys.argv', ['photo_cleaner.py', '--help']):
            with self.assertRaises(SystemExit):  # argparse exits after showing help
                from photo_cleaner import main
                main()
    
    def test_main_function_with_dry_run(self):
        """Test main function with dry run argument."""
        test_dir = tempfile.mkdtemp()
        try:
            with patch('sys.argv', ['photo_cleaner.py', test_dir, '--dry-run']):
                with patch('photo_cleaner.PhotoCleaner') as mock_cleaner:
                    mock_instance = MagicMock()
                    mock_cleaner.return_value = mock_instance
                    
                    from photo_cleaner import main
                    main()
                    
                    # Verify PhotoCleaner was created with correct arguments
                    mock_cleaner.assert_called_once_with(test_dir, True)
                    mock_instance.clean_photos.assert_called_once()
        finally:
            shutil.rmtree(test_dir)


if __name__ == '__main__':
    # Run the tests
    unittest.main(verbosity=2)
