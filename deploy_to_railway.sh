#!/bin/bash
# TestWeaver.AI - One-Click Railway Deployment
# Run this script to deploy your PWA to Railway for free

set -e

echo "🚀 TestWeaver.AI Railway Deployment"
echo "==================================="

# Check prerequisites
command -v railway >/dev/null 2>&1 || {
    echo "❌ Railway CLI not found. Installing..."
    curl -fsSL https://railway.app/install.sh | sh
}

command -v git >/dev/null 2>&1 || {
    echo "❌ Git not found. Please install Git first."
    exit 1
}

# Check if we're in the right directory
if [ ! -f "app.py" ] || [ ! -f "requirements.txt" ]; then
    echo "❌ Please run this script from the TestWeaver.AI directory"
    exit 1
fi

echo "✅ Prerequisites check passed"

# Initialize git repository if needed
if [ ! -d ".git" ]; then
    echo "📦 Initializing git repository..."
    git init
    git add .
    git commit -m "Initial commit: TestWeaver.AI PWA"
fi

# Login to Railway
echo "🔐 Logging into Railway..."
railway login

# Create new project
echo "🏗️  Creating Railway project..."
railway init --name testweaver-ai-pwa

# Add PostgreSQL database
echo "🗄️  Adding PostgreSQL database..."
railway add postgresql

# Set environment variables
echo "⚙️  Configuring environment variables..."
railway variables set FLASK_ENV=production
railway variables set FLASK_SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")

echo "✅ Environment configured"

# Deploy
echo "🚀 Deploying to Railway..."
railway up

# Get the app URL
APP_URL=$(railway domain)
echo ""
echo "🎉 Deployment successful!"
echo "🌐 Your TestWeaver.AI PWA is live at: $APP_URL"
echo ""
echo "📱 PWA Features:"
echo "   • Install app on mobile/desktop"
echo "   • Works offline"
echo "   • Fast loading with caching"
echo ""
echo "🔗 Next steps:"
echo "   1. Visit $APP_URL in your browser"
echo "   2. Look for the install prompt"
echo "   3. Test all features"
echo "   4. Share with beta testers!"
echo ""
echo "📖 For more details, see FREE_HOSTING_GUIDE.md"
