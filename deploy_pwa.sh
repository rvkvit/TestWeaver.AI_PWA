#!/bin/bash
# TestWeaver.AI PWA Deployment Script
# Run this script to prepare your application for deployment

echo "🚀 TestWeaver.AI PWA Deployment Preparation"
echo "=========================================="

# Check if Python is available
if ! command -v python &> /dev/null; then
    echo "❌ Python is not installed. Please install Python 3.7+ first."
    exit 1
fi

echo "✅ Python found: $(python --version)"

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Failed to install Python dependencies"
    exit 1
fi

echo "✅ Python dependencies installed"

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p static/icons
mkdir -p generated/scenarios
mkdir -p generated/testcases
mkdir -p generated/robot/tests
mkdir -p generated/robot/resources
mkdir -p generated/reports

echo "✅ Directories created"

# Generate PWA icons if PIL is available
if python -c "import PIL" &> /dev/null; then
    echo "🎨 Generating PWA icons..."
    python create_icons.py
    echo "✅ PWA icons generated"
else
    echo "⚠️  PIL not available. Please run 'pip install Pillow' and then 'python create_icons.py'"
fi

# Check if manifest.json exists
if [ ! -f "static/manifest.json" ]; then
    echo "❌ manifest.json not found. Please ensure PWA files are in place."
    exit 1
fi

echo "✅ manifest.json found"

# Check if service worker exists
if [ ! -f "static/sw.js" ]; then
    echo "❌ sw.js not found. Please ensure service worker is in place."
    exit 1
fi

echo "✅ Service worker found"

echo ""
echo "🎉 Deployment preparation complete!"
echo ""
echo "📋 Next Steps:"
echo "1. Configure your web server (nginx, Apache, etc.)"
echo "2. Set up SSL certificate for HTTPS (required for PWA)"
echo "3. Update manifest.json with your actual domain"
echo "4. Deploy to your hosting platform"
echo "5. Test PWA installation on various devices"
echo ""
echo "🔗 For beta testing:"
echo "- Share your deployment URL with beta testers"
echo "- Use the BETA_TESTING_GUIDE.md for instructions"
echo "- Monitor browser console for any errors"
echo ""
echo "Happy deploying! 🚀"
