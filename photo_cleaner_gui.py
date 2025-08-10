#!/usr/bin/env python3
"""
Photo Cleaner GUI Launcher

A launcher script that starts the web server and automatically opens a browser tab.
Shows a small control window to manage the server.

Usage:
    python photo_cleaner_gui.py
"""

import os
import sys
import time
import webbrowser
import subprocess
import signal
from pathlib import Path
from threading import Thread
import tkinter as tk
from tkinter import ttk, messagebox

# Import required modules
try:
    import requests
except ImportError:
    print("Installing required packages...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "requests"])
    import requests


class WebGUILauncher:
    """Launcher for the web-based GUI with a control window."""
    
    def __init__(self):
        self.server_process = None
        self.server_url = "http://localhost:15555"
        self.script_dir = Path(__file__).parent
        self.web_script = self.script_dir / "photo_cleaner_web.py"
        self.root = None
        self.status_label = None
        self.open_button = None
        self.stop_button = None
        
    def create_control_window(self):
        """Create the control window."""
        self.root = tk.Tk()
        self.root.title("Photo Cleaner - Server Control")
        self.root.geometry("400x200")
        self.root.resizable(False, False)
        
        # Set window icon (optional)
        try:
            # Try to set a nice icon if available
            self.root.iconname("Photo Cleaner")
        except:
            pass
        
        # Main frame
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Photo Cleaner", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, pady=(0, 10))
        
        # Status
        self.status_label = ttk.Label(main_frame, text="Starting server...", 
                                     font=("Arial", 10))
        self.status_label.grid(row=1, column=0, pady=(0, 20))
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 20))
        
        # Buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, sticky=(tk.W, tk.E))
        button_frame.columnconfigure(0, weight=1)
        button_frame.columnconfigure(1, weight=1)
        
        # Open browser button
        self.open_button = ttk.Button(button_frame, text="Open in Browser", 
                                     command=self.open_browser, state="disabled")
        self.open_button.grid(row=0, column=0, padx=(0, 5), sticky=(tk.W, tk.E))
        
        # Stop server button
        self.stop_button = ttk.Button(button_frame, text="Stop & Close", 
                                     command=self.close_application)
        self.stop_button.grid(row=0, column=1, padx=(5, 0), sticky=(tk.W, tk.E))
        
        # URL label (hidden initially)
        self.url_label = ttk.Label(main_frame, text="", 
                                  font=("Arial", 8), foreground="blue")
        self.url_label.grid(row=4, column=0, pady=(10, 0))
        
        # Bind window close event
        self.root.protocol("WM_DELETE_WINDOW", self.close_application)
        
        # Center the window
        self.center_window()
    
    def center_window(self):
        """Center the window on the screen."""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
    
    def update_status(self, message, show_progress=False):
        """Update the status label and progress bar."""
        if self.status_label:
            self.status_label.config(text=message)
        
        if show_progress:
            self.progress.start()
        else:
            self.progress.stop()
        
        if self.root:
            self.root.update_idletasks()
        
    def check_server_ready(self, timeout=30):
        """Check if the server is ready to accept connections."""
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                response = requests.get(self.server_url, timeout=1)
                if response.status_code == 200:
                    return True
            except requests.exceptions.RequestException:
                pass
            time.sleep(0.5)
            
            # Update GUI during wait
            if self.root:
                self.root.update_idletasks()
        return False
    
    def start_server(self):
        """Start the web server in a separate process."""
        try:
            self.update_status("Starting Photo Cleaner Web Server...", True)
            
            # Check if web script exists
            if not self.web_script.exists():
                self.update_status(f"Error: {self.web_script} not found!", False)
                messagebox.showerror("Error", f"Web script not found: {self.web_script}")
                return False
            
            # Start the server process
            self.server_process = subprocess.Popen(
                [sys.executable, str(self.web_script)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=str(self.script_dir),
                # On Windows, create a new process group
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == 'nt' else 0,
                # On Unix, start a new session
                preexec_fn=None if os.name == 'nt' else os.setsid
            )
            
            self.update_status("Waiting for server to start...", True)
            
            # Wait for server to be ready
            if self.check_server_ready():
                self.update_status("Server is running! Click 'Open in Browser' to use.", False)
                self.url_label.config(text=self.server_url)
                self.open_button.config(state="normal")
                
                # Automatically open browser
                self.open_browser()
                return True
            else:
                self.update_status("Server failed to start", False)
                messagebox.showerror("Error", "Server failed to start within timeout period")
                self.stop_server()
                return False
                
        except Exception as e:
            self.update_status("Error starting server", False)
            messagebox.showerror("Error", f"Error starting server: {e}")
            return False
    
    def open_browser(self):
        """Open the web browser to the application."""
        try:
            webbrowser.open(self.server_url)
            self.update_status("Server running - Browser opened", False)
        except Exception as e:
            messagebox.showerror("Error", f"Error opening browser: {e}\n\nPlease manually open: {self.server_url}")
    
    def stop_server(self):
        """Stop the web server."""
        if self.server_process:
            try:
                self.update_status("Stopping server...", True)
                
                if os.name == 'nt':
                    # Windows
                    self.server_process.send_signal(signal.CTRL_BREAK_EVENT)
                else:
                    # Unix-like systems
                    os.killpg(os.getpgid(self.server_process.pid), signal.SIGTERM)
                
                # Wait for process to terminate
                self.server_process.wait(timeout=5)
                
            except subprocess.TimeoutExpired:
                if os.name == 'nt':
                    self.server_process.kill()
                else:
                    os.killpg(os.getpgid(self.server_process.pid), signal.SIGKILL)
            except Exception as e:
                print(f"Error stopping server: {e}")
            finally:
                self.server_process = None
    
    def close_application(self):
        """Close the application and stop the server."""
        self.stop_server()
        if self.root:
            self.root.quit()
            self.root.destroy()
    
    def run(self):
        """Run the GUI launcher."""
        # Create and show the control window
        self.create_control_window()
        
        # Start server in background thread
        def start_server_thread():
            if not self.start_server():
                # If server fails to start, close the application
                self.root.after(0, self.close_application)
        
        thread = Thread(target=start_server_thread)
        thread.daemon = True
        thread.start()
        
        # Run the GUI main loop
        try:
            self.root.mainloop()
        except Exception as e:
            print(f"GUI Error: {e}")
        finally:
            self.stop_server()


def main():
    """Main function."""
    try:
        # Suppress tkinter deprecation warning
        os.environ['TK_SILENCE_DEPRECATION'] = '1'
        
        # Show brief startup message
        print("Photo Cleaner - Starting GUI...")
        
        launcher = WebGUILauncher()
        launcher.run()
        
    except ImportError as e:
        print(f"Error: Missing required module - {e}")
        print("Make sure tkinter is installed:")
        print("  - On macOS: tkinter should be included with Python")
        print("  - On Ubuntu/Debian: sudo apt-get install python3-tk")
        print("  - On CentOS/RHEL: sudo yum install tkinter")
        print("\nFallback options:")
        print("1. Run directly: python photo_cleaner_web.py")
        print("2. Use terminal interface: python photo_cleaner_interactive.py")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nInterrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"Unexpected error: {e}")
        print("\nFallback options:")
        print("1. Run directly: python photo_cleaner_web.py")
        print("2. Use terminal interface: python photo_cleaner_interactive.py")
        print("3. Use command line: python photo_cleaner.py [folder] --dry-run")
        sys.exit(1)


if __name__ == "__main__":
    main()
