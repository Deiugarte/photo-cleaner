# Photo Cleaner

A Python script that helps clean up photo folders by deleting RAW and RAF files that don't have corresponding JPEG or JPG files.

## Description

When working with RAW photo files, photographers often end up with both RAW files (.RAW, .RAF) and processed JPEG files (.JPG, .JPEG) in the same folder. This script helps you clean up by removing RAW files that don't have a corresponding JPEG file with the same base name.

## Features

- Supports .RAW and .RAF file formats
- Supports .JPG and .JPEG file formats (case insensitive)
- Dry run mode to preview what would be deleted
- Interactive confirmation before deleting files
- Clear error handling and user feedback
- **Multiple user interfaces**: Command line, Desktop GUI, Web GUI, and Interactive terminal
- Cross-platform compatibility (Windows, macOS, Linux)

## User Interfaces

### 1. Desktop Client (Recommended)

A standalone desktop application with a native GUI - **no browser required**:

```bash
python photo_cleaner_desktop.py
```

Features:
- 🖥️ **Native desktop application** (uses Tkinter)
- 📁 Folder browser with easy selection
- ☑️ Dry run toggle (preview before deleting)
- 📋 Scrollable file list with sizes
- 🎯 One-click scanning and cleaning
- ✅ No web browser or server needed
- 💾 Lightweight and fast

**Perfect for users who want a simple desktop app without running a web server!**

### 2. Command Line Interface (CLI)

The original command-line interface for advanced users and automation:

```bash
python photo_cleaner.py /path/to/your/photo/folder
```

### 3. Web GUI

A modern web-based interface that runs in your browser:

```bash
python photo_cleaner_web.py
```

Then open http://localhost:15555 in your browser. Features:
- 📁 Folder selection with path input
- ☑️ Dry run checkbox (enabled by default)
- 📋 File list preview with sizes
- 🎯 One-click scanning and cleaning
- 💻 Works on any device with a web browser

### 4. Interactive Terminal

A user-friendly menu-driven terminal interface:

```bash
python photo_cleaner_interactive.py
```

Features:
- 📚 Step-by-step guided workflow
- 🔧 Easy mode switching (dry run/deletion)
- 📊 Detailed file information and statistics
- ❓ Built-in help and safety tips
- ⚡ Real-time feedback and progress

## Usage Examples

### Command Line Usage

#### Basic Usage

```bash
python photo_cleaner.py /path/to/your/photo/folder
```

#### Dry Run (Preview Mode)

To see what files would be deleted without actually deleting them:

```bash
python photo_cleaner.py /path/to/your/photo/folder --dry-run
```

### GUI Usage

For a more user-friendly experience, use one of the GUI interfaces:

```bash
# Desktop client (recommended - no browser needed!)
python photo_cleaner_desktop.py

# Web interface
python photo_cleaner_web.py

# Interactive terminal interface
python photo_cleaner_interactive.py
```

## Example

If your folder contains:
- `IMG_001.RAW` (no corresponding JPEG)
- `IMG_002.RAW` + `IMG_002.JPG` (has corresponding JPEG)
- `IMG_003.RAF` (no corresponding JPEG)
- `IMG_004.RAF` + `IMG_004.jpeg` (has corresponding JPEG)

The script will identify `IMG_001.RAW` and `IMG_003.RAF` for deletion since they don't have corresponding JPEG files.

## Requirements

- Python 3.6 or higher
- No external dependencies for the command line script (uses only standard library)
- Tkinter (for desktop client): Usually included with Python, but may need installation on some Linux systems
  - Ubuntu/Debian: `sudo apt-get install python3-tk`
  - Fedora: `sudo dnf install python3-tkinter`
- Flask (for web GUI): `pip install flask`
- pytest (for running tests): `pip install pytest`
- PyInstaller (for building executables): `pip install pyinstaller`

## Safety Features

- **Dry run mode**: Test the script safely with `--dry-run`
- **Interactive confirmation**: The script asks for confirmation before deleting files
- **Clear feedback**: Shows exactly which files will be deleted
- **Error handling**: Gracefully handles permission errors and missing files

## Installation

1. Clone or download the script
2. Install test dependencies (optional):
   ```bash
   pip install -r requirements.txt
   ```
3. Make it executable (optional):
   ```bash
   chmod +x photo_cleaner.py
   ```

## Testing

The project includes comprehensive unit tests to ensure reliability. To run the tests:

### Using pytest (recommended):
```bash
python -m pytest test_photo_cleaner.py -v
```

### Using standard unittest:
```bash
python test_photo_cleaner.py
```

### Test Coverage
The test suite covers:
- File detection and matching logic
- Case-insensitive filename matching
- Dry run functionality
- Error handling scenarios
- User interaction flows
- Edge cases (nonexistent folders, permission errors, etc.)

## Building Executables

You can build standalone executables that don't require Python to be installed on the target system.

### Local Build

Use the included build script:
```bash
python build.py
```

This will:
1. Run all tests to ensure quality
2. Build a standalone executable using PyInstaller
3. Place the executable in the `dist/` folder
4. Test the executable to ensure it works

### Manual Build

If you prefer to build manually:
```bash
# Install PyInstaller
pip install pyinstaller

# Build the executable
pyinstaller --onefile --name photo-cleaner photo_cleaner.py

# The executable will be in dist/photo-cleaner
```

### GitHub Actions CI/CD

The project includes a GitHub Actions workflow (`.github/workflows/build-and-test.yml`) that:

1. **Tests** the code on multiple Python versions (3.8-3.12)
2. **Builds** executables for Windows, macOS, and Linux
3. **Creates artifacts** for each platform that can be downloaded
4. **Automatically releases** executables when you create a GitHub release

#### Workflow Triggers:
- **Push** to `main` or `develop` branches
- **Pull requests** to `main`
- **GitHub releases** (automatically attaches executables)

#### Artifacts:
- `photo-cleaner-windows.exe` (Windows)
- `photo-cleaner-macos` (macOS)
- `photo-cleaner-linux` (Linux)

## Contributing

Feel free to submit issues or pull requests to improve the script.

## License

This project is open source and available under the MIT License.
