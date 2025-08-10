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

## Usage

### Basic Usage

```bash
python photo_cleaner.py /path/to/your/photo/folder
```

### Dry Run (Preview Mode)

To see what files would be deleted without actually deleting them:

```bash
python photo_cleaner.py /path/to/your/photo/folder --dry-run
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
- No external dependencies for the main script (uses only standard library)
- pytest (for running tests)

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

## Contributing

Feel free to submit issues or pull requests to improve the script.

## License

This project is open source and available under the MIT License.
