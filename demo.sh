#!/bin/bash
# Demo script to show how to use the photo-cleaner executable

echo "📸 Photo Cleaner Demo"
echo "===================="

# Check if executable exists
if [ ! -f "dist/photo-cleaner" ]; then
    echo "❌ Executable not found! Please build it first:"
    echo "   python build.py"
    exit 1
fi

echo "✅ Found photo-cleaner executable"
echo "📁 Size: $(du -h dist/photo-cleaner | cut -f1)"
echo ""

# Create demo folder
echo "🗂️  Creating demo folder with test files..."
mkdir -p demo_photos

# Create test files
touch demo_photos/IMG_001.RAW     # Will be deleted (no JPEG)
touch demo_photos/IMG_002.RAW     # Will be kept (has JPEG)
touch demo_photos/IMG_002.jpg
touch demo_photos/IMG_003.raf     # Will be deleted (no JPEG)
touch demo_photos/IMG_004.RAF     # Will be kept (has JPEG)
touch demo_photos/IMG_004.JPEG
touch demo_photos/vacation.raw    # Will be deleted (no JPEG)

echo "Created files:"
ls -la demo_photos/

echo ""
echo "🧪 Running photo-cleaner in dry-run mode..."
echo "----------------------------------------"
./dist/photo-cleaner demo_photos --dry-run

echo ""
echo "✅ Demo completed!"
echo ""
echo "To actually clean the folder, run:"
echo "   ./dist/photo-cleaner demo_photos"
echo ""
echo "To clean up demo files:"
echo "   rm -rf demo_photos"
