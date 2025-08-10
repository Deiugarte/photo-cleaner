#!/usr/bin/env python3
"""
Photo Cleaner Web GUI

A simple web-based graphical user interface for the Photo Cleaner script.
Allows users to select a folder, preview files to be deleted, and perform the cleanup.

Usage:
    python photo_cleaner_web.py
    Then open http://localhost:5000 in your browser
"""

import os
import sys
import json
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_from_directory

# Import the PhotoCleaner class from the main module
try:
    from photo_cleaner import PhotoCleaner
except ImportError:
    # If we can't import, add current directory to path
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from photo_cleaner import PhotoCleaner

app = Flask(__name__)

# Configure Flask app to prevent common 403 issues
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Global state
current_scan_result = {
    'folder_path': '',
    'files_to_delete': [],
    'cleaner': None
}


@app.after_request
def after_request(response):
    """Add headers to prevent caching and CORS issues."""
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response


@app.route('/')
def index():
    """Serve the main page."""
    try:
        return render_template('index.html')
    except Exception as e:
        # If template fails, create it and try again
        create_template()
        return render_template('index.html')


@app.route('/api/scan', methods=['POST'])
def scan_folder():
    """Scan a folder for files to delete."""
    try:
        data = request.get_json()
        folder_path = data.get('folder_path', '')
        
        if not folder_path or not os.path.isdir(folder_path):
            return jsonify({'error': 'Invalid folder path'}), 400
        
        # Create cleaner and scan
        cleaner = PhotoCleaner(folder_path, dry_run=True)
        files_to_delete = cleaner.get_raw_files_to_delete()
        
        # Store results
        current_scan_result['folder_path'] = folder_path
        current_scan_result['files_to_delete'] = [str(f) for f in files_to_delete]
        current_scan_result['cleaner'] = cleaner
        
        # Prepare response
        file_list = []
        for file_path in files_to_delete:
            try:
                rel_path = Path(file_path).relative_to(Path(folder_path))
                display_name = str(rel_path)
            except ValueError:
                display_name = Path(file_path).name
            
            file_list.append({
                'name': display_name,
                'full_path': str(file_path),
                'size': file_path.stat().st_size if file_path.exists() else 0
            })
        
        return jsonify({
            'success': True,
            'count': len(files_to_delete),
            'files': file_list
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/clean', methods=['POST'])
def clean_files():
    """Clean (delete) the files."""
    try:
        data = request.get_json()
        dry_run = data.get('dry_run', True)
        
        if not current_scan_result['files_to_delete']:
            return jsonify({'error': 'No files to clean. Please scan first.'}), 400
        
        if dry_run:
            return jsonify({
                'success': True,
                'dry_run': True,
                'message': f"DRY RUN: Would delete {len(current_scan_result['files_to_delete'])} files"
            })
        
        # Perform actual deletion
        deleted_count = 0
        errors = []
        
        for file_path_str in current_scan_result['files_to_delete']:
            try:
                file_path = Path(file_path_str)
                if file_path.exists():
                    file_path.unlink()
                    deleted_count += 1
            except OSError as e:
                errors.append(f"{Path(file_path_str).name}: {str(e)}")
        
        return jsonify({
            'success': True,
            'dry_run': False,
            'deleted_count': deleted_count,
            'total_count': len(current_scan_result['files_to_delete']),
            'errors': errors
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# Create templates directory and HTML template
def create_template():
    """Create the HTML template."""
    template_dir = Path(__file__).parent / 'templates'
    template_dir.mkdir(exist_ok=True)
    
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Photo Cleaner</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            max-width: 1000px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            text-align: center;
            margin-bottom: 30px;
        }
        .form-group {
            margin-bottom: 20px;
        }
        label {
            display: block;
            margin-bottom: 5px;
            font-weight: bold;
            color: #555;
        }
        input[type="text"] {
            width: 100%;
            padding: 12px;
            border: 2px solid #ddd;
            border-radius: 5px;
            font-size: 14px;
            box-sizing: border-box;
        }
        input[type="text"]:focus {
            border-color: #007bff;
            outline: none;
        }
        .checkbox-group {
            display: flex;
            align-items: center;
            gap: 10px;
            margin: 20px 0;
        }
        input[type="checkbox"] {
            transform: scale(1.2);
        }
        .button-group {
            display: flex;
            gap: 10px;
            margin: 20px 0;
        }
        button {
            padding: 12px 24px;
            border: none;
            border-radius: 5px;
            font-size: 14px;
            font-weight: bold;
            cursor: pointer;
            transition: background-color 0.3s;
        }
        .btn-primary {
            background-color: #007bff;
            color: white;
        }
        .btn-primary:hover {
            background-color: #0056b3;
        }
        .btn-primary:disabled {
            background-color: #6c757d;
            cursor: not-allowed;
        }
        .btn-success {
            background-color: #28a745;
            color: white;
        }
        .btn-success:hover {
            background-color: #218838;
        }
        .btn-warning {
            background-color: #ffc107;
            color: black;
        }
        .btn-warning:hover {
            background-color: #e0a800;
        }
        .results {
            margin-top: 30px;
            padding: 20px;
            border: 2px solid #ddd;
            border-radius: 5px;
            background-color: #f8f9fa;
        }
        .file-list {
            max-height: 300px;
            overflow-y: auto;
            border: 1px solid #ddd;
            border-radius: 5px;
            background: white;
            margin-top: 10px;
        }
        .file-item {
            padding: 8px 12px;
            border-bottom: 1px solid #eee;
            font-family: monospace;
            font-size: 13px;
        }
        .file-item:last-child {
            border-bottom: none;
        }
        .status {
            padding: 10px;
            border-radius: 5px;
            margin: 10px 0;
        }
        .status-info {
            background-color: #d1ecf1;
            color: #0c5460;
            border: 1px solid #bee5eb;
        }
        .status-success {
            background-color: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }
        .status-error {
            background-color: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }
        .loading {
            display: none;
            text-align: center;
            margin: 20px 0;
        }
        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #007bff;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto;
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        .folder-help {
            font-size: 12px;
            color: #666;
            margin-top: 5px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📸 Photo Cleaner</h1>
        
        <div class="form-group">
            <label for="folderPath">Photo Folder Path:</label>
            <input type="text" id="folderPath" placeholder="Enter the full path to your photo folder">
            <div class="folder-help">
                Enter the complete path to the folder containing your photos (e.g., /Users/username/Pictures/Photos)
            </div>
        </div>
        
        <div class="checkbox-group">
            <input type="checkbox" id="dryRun" checked>
            <label for="dryRun">Dry run mode (preview only, don't delete files)</label>
        </div>
        
        <div class="button-group">
            <button id="scanBtn" class="btn-primary" onclick="scanFolder()">Scan for Files</button>
            <button id="cleanBtn" class="btn-success" onclick="cleanFiles()" disabled>Clean Files</button>
        </div>
        
        <div id="loading" class="loading">
            <div class="spinner"></div>
            <p>Processing...</p>
        </div>
        
        <div id="status"></div>
        
        <div id="results" class="results" style="display: none;">
            <h3>Files to be Deleted:</h3>
            <div id="fileCount"></div>
            <div id="fileList" class="file-list"></div>
        </div>
    </div>

    <script>
        let currentScanResult = null;

        function showLoading() {
            document.getElementById('loading').style.display = 'block';
            document.getElementById('scanBtn').disabled = true;
            document.getElementById('cleanBtn').disabled = true;
        }

        function hideLoading() {
            document.getElementById('loading').style.display = 'none';
            document.getElementById('scanBtn').disabled = false;
        }

        function showStatus(message, type = 'info') {
            const statusDiv = document.getElementById('status');
            statusDiv.innerHTML = `<div class="status status-${type}">${message}</div>`;
        }

        function scanFolder() {
            const folderPath = document.getElementById('folderPath').value.trim();
            
            if (!folderPath) {
                showStatus('Please enter a folder path', 'error');
                return;
            }

            showLoading();
            showStatus('Scanning folder...', 'info');
            document.getElementById('results').style.display = 'none';

            fetch('/api/scan', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ folder_path: folderPath })
            })
            .then(response => response.json())
            .then(data => {
                hideLoading();
                
                if (data.error) {
                    showStatus(`Error: ${data.error}`, 'error');
                    return;
                }

                currentScanResult = data;
                
                if (data.count === 0) {
                    showStatus('No orphaned RAW files found in this folder', 'success');
                    document.getElementById('results').style.display = 'none';
                } else {
                    const dryRunMode = document.getElementById('dryRun').checked ? ' (preview mode)' : ' (deletion mode)';
                    showStatus(`Found ${data.count} orphaned RAW files${dryRunMode}`, 'info');
                    
                    document.getElementById('fileCount').textContent = `${data.count} files found:`;
                    
                    const fileListDiv = document.getElementById('fileList');
                    fileListDiv.innerHTML = '';
                    
                    data.files.forEach(file => {
                        const fileDiv = document.createElement('div');
                        fileDiv.className = 'file-item';
                        const sizeKB = Math.round(file.size / 1024);
                        fileDiv.textContent = `${file.name} (${sizeKB} KB)`;
                        fileListDiv.appendChild(fileDiv);
                    });
                    
                    document.getElementById('results').style.display = 'block';
                    document.getElementById('cleanBtn').disabled = false;
                }
            })
            .catch(error => {
                hideLoading();
                showStatus(`Network error: ${error.message}`, 'error');
            });
        }

        function cleanFiles() {
            if (!currentScanResult) {
                showStatus('Please scan for files first', 'error');
                return;
            }

            const dryRun = document.getElementById('dryRun').checked;
            
            if (!dryRun) {
                if (!confirm(`Are you sure you want to permanently delete ${currentScanResult.count} files?`)) {
                    return;
                }
            }

            showLoading();
            showStatus(dryRun ? 'Running preview...' : 'Deleting files...', 'info');

            fetch('/api/clean', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ dry_run: dryRun })
            })
            .then(response => response.json())
            .then(data => {
                hideLoading();
                
                if (data.error) {
                    showStatus(`Error: ${data.error}`, 'error');
                    return;
                }

                if (data.dry_run) {
                    showStatus(data.message, 'info');
                } else {
                    let message = `Successfully deleted ${data.deleted_count} out of ${data.total_count} files.`;
                    if (data.errors && data.errors.length > 0) {
                        message += ` Errors: ${data.errors.join(', ')}`;
                        showStatus(message, 'error');
                    } else {
                        showStatus(message, 'success');
                    }
                    
                    // Re-scan to show updated results
                    setTimeout(() => {
                        scanFolder();
                    }, 1000);
                }
            })
            .catch(error => {
                hideLoading();
                showStatus(`Network error: ${error.message}`, 'error');
            });
        }

        // Enable scan button when folder path is entered
        document.getElementById('folderPath').addEventListener('input', function() {
            const hasPath = this.value.trim().length > 0;
            document.getElementById('scanBtn').disabled = !hasPath;
        });

        // Update clean button label based on dry run mode
        document.getElementById('dryRun').addEventListener('change', function() {
            const cleanBtn = document.getElementById('cleanBtn');
            cleanBtn.textContent = this.checked ? 'Preview Files' : 'Delete Files';
            cleanBtn.className = this.checked ? 'btn-warning' : 'btn-success';
        });
    </script>
</body>
</html>"""
    
    with open(template_dir / 'index.html', 'w') as f:
        f.write(html_content)


def main():
    """Main function to run the web application."""
    # Create template
    create_template()
    
    print("Photo Cleaner Web GUI")
    print("====================")
    print("Starting web server...")
    print("Open your browser and go to: http://localhost:15555")
    print("Press Ctrl+C to stop the server")
    
    try:
        app.run(host='0.0.0.0', port=15555, debug=False)
    except KeyboardInterrupt:
        print("\nShutting down...")


if __name__ == "__main__":
    main()
