#!/bin/bash
# TestWeaver.AI - Render Deployment Script
# Alternative deployment option with excellent free tier

set -e

echo "🚀 TestWeaver.AI Render Deployment"
echo "=================================="

# Check prerequisites
command -v git >/dev/null 2>&1 || {
    echo "❌ Git not found. Please install Git first."
    exit 1
}

if [ ! -f "app.py" ] || [ ! -f "requirements.txt" ]; then
    echo "❌ Please run this script from the TestWeaver.AI directory"
    exit 1
fi

echo "✅ Prerequisites check passed"

# Create render.yaml configuration
echo "📝 Creating Render configuration..."
cat > render.yaml << 'EOF'
services:
  - type: web
    name: testweaver-ai-pwa
    env: python
    plan: free
    buildCommand: pip install -r requirements.txt
    startCommand: python app.py
    autoDeploy: false
    healthCheckPath: /health
    envVars:
      - key: FLASK_ENV
        value: production
      - key: FLASK_SECRET_KEY
        generateValue: true
      - key: PYTHON_VERSION
        value: 3.9.0
EOF

echo "✅ render.yaml created"

# Initialize git repository if needed
if [ ! -d ".git" ]; then
    echo "📦 Initializing git repository..."
    git init
    git add .
    git commit -m "Initial commit: TestWeaver.AI PWA"
fi

echo ""
echo "🎯 Next Steps for Render Deployment:"
echo "===================================="
echo ""
echo "1. 📝 Push to GitHub:"
echo "   git remote add origin https://github.com/YOUR_USERNAME/testweaver-ai.git"
echo "   git push -u origin main"
echo ""
echo "2. 🌐 Sign up at Render.com (if not already)"
echo "   Go to: https://render.com"
echo ""
echo "3. 🔗 Connect GitHub Repository:"
echo "   • Click 'New' → 'Blueprint'"
echo "   • Connect your GitHub repo"
echo "   • Select 'render.yaml' as config file"
echo ""
echo "4. ⚙️ Configure Service:"
echo "   • Service Name: testweaver-ai-pwa"
echo "   • Runtime: Python"
echo "   • Build Command: pip install -r requirements.txt"
echo "   • Start Command: python app.py"
echo ""
echo "5. 🚀 Deploy:"
echo "   • Click 'Create Web Service'"
echo "   • Wait for deployment to complete"
echo "   • Get your .onrender.com URL"
echo ""
echo "6. 📱 Test PWA:"
echo "   • Visit your Render URL"
echo "   • Install the PWA"
echo "   • Test offline functionality"
echo ""
echo "💡 Tips:"
echo "   • Render free tier includes PostgreSQL"
echo "   • Automatic HTTPS provided"
echo "   • GitHub integration for auto-deployment"
echo "   • Check logs at Render dashboard if issues occur"
echo ""
echo "📖 For detailed instructions, see FREE_HOSTING_GUIDE.md"
