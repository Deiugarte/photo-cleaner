#!/usr/bin/env python3
"""
Photo Cleaner - Desktop Client
A standalone desktop application for cleaning orphaned RAW/RAF photo files.
No browser or web server required.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from pathlib import Path
from typing import List, Optional
import sys
import os

# Import the core PhotoCleaner class
from photo_cleaner import PhotoCleaner


class PhotoCleanerDesktop:
    """Desktop GUI application for Photo Cleaner using Tkinter."""

    def __init__(self, root):
        """Initialize the desktop application.

        Args:
            root: The Tkinter root window
        """
        self.root = root
        self.root.title("Photo Cleaner - Desktop Client")
        self.root.geometry("800x600")
        self.root.minsize(600, 400)

        # Application state
        self.folder_path = tk.StringVar()
        self.dry_run = tk.BooleanVar(value=True)  # Default to dry-run mode
        self.files_to_delete: List[Path] = []
        self.cleaner: Optional[PhotoCleaner] = None

        # Set up the UI
        self._create_widgets()
        self._setup_layout()

        # Set window icon and styling
        self._apply_styling()

        # Center window on screen
        self._center_window()

    def _create_widgets(self):
        """Create all UI widgets."""

        # Header frame
        self.header_frame = ttk.Frame(self.root, padding="10")
        self.header_label = ttk.Label(
            self.header_frame,
            text="📸 Photo Cleaner - Desktop Client",
            font=("Arial", 16, "bold")
        )

        # Folder selection frame
        self.folder_frame = ttk.Frame(self.root, padding="10")
        self.folder_label = ttk.Label(self.folder_frame, text="Folder Path:")
        self.folder_entry = ttk.Entry(
            self.folder_frame,
            textvariable=self.folder_path,
            width=50
        )
        self.browse_button = ttk.Button(
            self.folder_frame,
            text="Browse...",
            command=self._browse_folder
        )

        # Options frame
        self.options_frame = ttk.Frame(self.root, padding="10")
        self.dry_run_check = ttk.Checkbutton(
            self.options_frame,
            text="Dry Run Mode (Preview only, don't delete)",
            variable=self.dry_run,
            command=self._update_clean_button_text
        )

        # Action buttons frame
        self.button_frame = ttk.Frame(self.root, padding="10")
        self.scan_button = ttk.Button(
            self.button_frame,
            text="Scan for Files",
            command=self._scan_folder,
            width=20
        )
        self.clean_button = ttk.Button(
            self.button_frame,
            text="Preview Files",
            command=self._clean_files,
            width=20,
            state="disabled"
        )

        # File list frame
        self.list_frame = ttk.LabelFrame(
            self.root,
            text="Files to Delete",
            padding="10"
        )

        # Create text widget with scrollbar for file list
        self.file_list = scrolledtext.ScrolledText(
            self.list_frame,
            height=15,
            width=70,
            wrap=tk.WORD,
            font=("Courier", 9),
            state="disabled"
        )

        # Status frame
        self.status_frame = ttk.Frame(self.root, padding="10")
        self.status_label = ttk.Label(
            self.status_frame,
            text="Ready. Select a folder and click 'Scan for Files' to begin.",
            foreground="blue",
            wraplength=750
        )

        # File count label
        self.count_label = ttk.Label(
            self.status_frame,
            text="Files found: 0",
            font=("Arial", 10, "bold")
        )

    def _setup_layout(self):
        """Arrange widgets in the window."""

        # Header
        self.header_frame.pack(fill=tk.X)
        self.header_label.pack()

        # Folder selection
        self.folder_frame.pack(fill=tk.X)
        self.folder_label.pack(side=tk.LEFT, padx=(0, 5))
        self.folder_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self.browse_button.pack(side=tk.LEFT)

        # Options
        self.options_frame.pack(fill=tk.X)
        self.dry_run_check.pack(anchor=tk.W)

        # Action buttons
        self.button_frame.pack(fill=tk.X)
        self.scan_button.pack(side=tk.LEFT, padx=5)
        self.clean_button.pack(side=tk.LEFT, padx=5)

        # File list
        self.list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.file_list.pack(fill=tk.BOTH, expand=True)

        # Status
        self.status_frame.pack(fill=tk.X)
        self.count_label.pack(anchor=tk.W)
        self.status_label.pack(fill=tk.X, pady=(5, 0))

    def _apply_styling(self):
        """Apply custom styling to the application."""
        style = ttk.Style()

        # Use a modern theme if available
        available_themes = style.theme_names()
        if 'clam' in available_themes:
            style.theme_use('clam')
        elif 'alt' in available_themes:
            style.theme_use('alt')

        # Configure colors
        style.configure('TButton', padding=6)
        style.configure('TLabel', padding=3)
        style.configure('TCheckbutton', padding=3)

    def _center_window(self):
        """Center the window on the screen."""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def _browse_folder(self):
        """Open folder browser dialog."""
        folder = filedialog.askdirectory(
            title="Select Folder to Scan for Orphaned RAW Files"
        )
        if folder:
            self.folder_path.set(folder)
            self._show_status("Folder selected. Click 'Scan for Files' to scan.", "info")

    def _update_clean_button_text(self):
        """Update the clean button text based on dry-run mode."""
        if self.dry_run.get():
            self.clean_button.config(text="Preview Files")
        else:
            self.clean_button.config(text="Delete Files")

    def _show_status(self, message: str, status_type: str = "info"):
        """Display a status message.

        Args:
            message: The message to display
            status_type: Type of status - 'info', 'success', or 'error'
        """
        colors = {
            "info": "blue",
            "success": "green",
            "error": "red"
        }
        self.status_label.config(
            text=message,
            foreground=colors.get(status_type, "black")
        )
        self.root.update_idletasks()

    def _update_file_list(self, files: List[Path]):
        """Update the file list display.

        Args:
            files: List of file paths to display
        """
        self.file_list.config(state="normal")
        self.file_list.delete(1.0, tk.END)

        if not files:
            self.file_list.insert(tk.END, "No orphaned RAW files found.")
        else:
            for file_path in files:
                # Get file size
                try:
                    size_bytes = file_path.stat().st_size
                    size_kb = size_bytes / 1024
                    self.file_list.insert(
                        tk.END,
                        f"{file_path.name} ({size_kb:.1f} KB)\n"
                    )
                except Exception:
                    self.file_list.insert(tk.END, f"{file_path.name}\n")

        self.file_list.config(state="disabled")

    def _update_count_label(self, count: int):
        """Update the file count label.

        Args:
            count: Number of files found
        """
        self.count_label.config(text=f"Files found: {count}")

    def _scan_folder(self):
        """Scan the selected folder for orphaned RAW files."""
        folder = self.folder_path.get().strip()

        if not folder:
            messagebox.showwarning(
                "No Folder Selected",
                "Please select a folder to scan."
            )
            return

        folder_path = Path(folder)

        if not folder_path.exists():
            messagebox.showerror(
                "Folder Not Found",
                f"The folder '{folder}' does not exist."
            )
            return

        if not folder_path.is_dir():
            messagebox.showerror(
                "Invalid Path",
                f"'{folder}' is not a directory."
            )
            return

        # Show scanning status
        self._show_status("Scanning folder...", "info")
        self.scan_button.config(state="disabled")
        self.clean_button.config(state="disabled")
        self.root.update_idletasks()

        try:
            # Create PhotoCleaner instance
            self.cleaner = PhotoCleaner(str(folder_path), dry_run=True)

            # Get files to delete
            self.files_to_delete = self.cleaner.get_raw_files_to_delete()

            # Update UI
            self._update_file_list(self.files_to_delete)
            self._update_count_label(len(self.files_to_delete))

            # Enable clean button if files were found
            if self.files_to_delete:
                self.clean_button.config(state="normal")
                self._show_status(
                    f"Scan complete. Found {len(self.files_to_delete)} orphaned RAW file(s).",
                    "success"
                )
            else:
                self._show_status(
                    "Scan complete. No orphaned RAW files found.",
                    "success"
                )

        except Exception as e:
            messagebox.showerror(
                "Scan Error",
                f"An error occurred while scanning:\n{str(e)}"
            )
            self._show_status(f"Error: {str(e)}", "error")

        finally:
            self.scan_button.config(state="normal")

    def _clean_files(self):
        """Clean (or preview) the orphaned files."""
        if not self.files_to_delete:
            messagebox.showinfo(
                "No Files",
                "No files to delete. Please scan first."
            )
            return

        is_dry_run = self.dry_run.get()

        # If not dry run, confirm deletion
        if not is_dry_run:
            response = messagebox.askyesno(
                "Confirm Deletion",
                f"Are you sure you want to permanently delete {len(self.files_to_delete)} file(s)?\n\n"
                "This action cannot be undone!",
                icon="warning"
            )
            if not response:
                return

        # Show processing status
        action = "Previewing" if is_dry_run else "Deleting"
        self._show_status(f"{action} files...", "info")
        self.clean_button.config(state="disabled")
        self.scan_button.config(state="disabled")
        self.root.update_idletasks()

        try:
            if is_dry_run:
                # Just show preview
                file_list = "\n".join([f"  - {f.name}" for f in self.files_to_delete[:10]])
                if len(self.files_to_delete) > 10:
                    file_list += f"\n  ... and {len(self.files_to_delete) - 10} more"

                messagebox.showinfo(
                    "Preview Mode",
                    f"Would delete {len(self.files_to_delete)} file(s):\n\n{file_list}\n\n"
                    "Disable 'Dry Run Mode' to actually delete these files."
                )
                self._show_status(
                    f"Preview complete. {len(self.files_to_delete)} file(s) would be deleted.",
                    "info"
                )
            else:
                # Actually delete files
                self.cleaner.dry_run = False
                deleted_count = 0
                failed_files = []

                for file_path in self.files_to_delete:
                    try:
                        file_path.unlink()
                        deleted_count += 1
                    except Exception as e:
                        failed_files.append((file_path, str(e)))

                # Show results
                if failed_files:
                    error_msg = "\n".join([f"  - {f[0].name}: {f[1]}" for f in failed_files[:5]])
                    if len(failed_files) > 5:
                        error_msg += f"\n  ... and {len(failed_files) - 5} more errors"

                    messagebox.showwarning(
                        "Deletion Completed with Errors",
                        f"Deleted {deleted_count} file(s).\n"
                        f"Failed to delete {len(failed_files)} file(s):\n\n{error_msg}"
                    )
                    self._show_status(
                        f"Deleted {deleted_count} file(s). {len(failed_files)} failed.",
                        "error"
                    )
                else:
                    messagebox.showinfo(
                        "Deletion Complete",
                        f"Successfully deleted {deleted_count} file(s)."
                    )
                    self._show_status(
                        f"Successfully deleted {deleted_count} file(s).",
                        "success"
                    )

                # Clear the list and rescan
                self.files_to_delete = []
                self._update_file_list([])
                self._update_count_label(0)

                # Auto-rescan to refresh the list
                self.root.after(500, self._scan_folder)

        except Exception as e:
            messagebox.showerror(
                "Error",
                f"An error occurred:\n{str(e)}"
            )
            self._show_status(f"Error: {str(e)}", "error")

        finally:
            self.clean_button.config(state="normal")
            self.scan_button.config(state="normal")

    def run(self):
        """Start the application main loop."""
        self.root.mainloop()


def main():
    """Main entry point for the desktop application."""
    root = tk.Tk()
    app = PhotoCleanerDesktop(root)
    app.run()


if __name__ == "__main__":
    main()
