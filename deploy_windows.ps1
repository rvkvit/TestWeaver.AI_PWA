# TestWeaver.AI - Windows Deployment Scripts
# For Windows users who want to deploy to free hosting platforms

Write-Host "TestWeaver.AI Windows Deployment Guide" -ForegroundColor Green
Write-Host "=========================================" -ForegroundColor Green

# Check if Git is available
try {
    $gitVersion = git --version 2>$null
    if ($gitVersion) {
        Write-Host "Git found: $gitVersion" -ForegroundColor Green
    } else {
        Write-Host "Git not found. Please install Git from: https://git-scm.com/download/win" -ForegroundColor Red
        exit 1
    }
} catch {
    Write-Host "Git not found. Please install Git from: https://git-scm.com/download/win" -ForegroundColor Red
    exit 1
}

# Check if we're in the right directory
if (!(Test-Path "app.py") -or !(Test-Path "requirements.txt")) {
    Write-Host "Please run this script from the TestWeaver.AI directory" -ForegroundColor Red
    exit 1
}

Write-Host "Prerequisites check passed" -ForegroundColor Green

# Function to setup Railway deployment
function Deploy-ToRailway {
    Write-Host "Setting up Railway deployment..." -ForegroundColor Cyan

    try {
        $railwayVersion = railway --version 2>$null
        if ($railwayVersion) {
            Write-Host "Railway CLI found: $railwayVersion" -ForegroundColor Green
        } else {
            Write-Host "Railway CLI not found" -ForegroundColor Yellow
            Write-Host "Please manually install Railway CLI for Windows from:" -ForegroundColor Yellow
            Write-Host "   https://docs.railway.app/develop/cli#windows" -ForegroundColor Blue
            Write-Host "   Then run: railway login" -ForegroundColor Yellow
            return
        }
    } catch {
        Write-Host "Railway CLI not found" -ForegroundColor Red
        Write-Host "Please install from: https://docs.railway.app/develop/cli#windows" -ForegroundColor Yellow
        Write-Host "   Then run: railway login" -ForegroundColor Yellow
        return
    }

    # Check git repository
    if (!(Test-Path ".git")) {
        Write-Host "Initializing git repository..." -ForegroundColor Yellow
        git init
        git add .
        git commit -m "Initial commit: TestWeaver.AI PWA"
    }

    Write-Host "Railway deployment commands:" -ForegroundColor Yellow
    Write-Host "   railway login" -ForegroundColor White
    Write-Host "   railway init --name testweaver-ai-pwa" -ForegroundColor White
    Write-Host "   railway add postgresql" -ForegroundColor White
    Write-Host "   railway up" -ForegroundColor White
    Write-Host "   railway domain  # Get your app URL" -ForegroundColor White

    Write-Host ""
    Write-Host "Railway deployment setup complete!" -ForegroundColor Green
}

# Function to setup Render deployment
function Deploy-ToRender {
    Write-Host "Setting up Render deployment..." -ForegroundColor Cyan

    # Create render.yaml configuration
    Write-Host "Creating Render configuration..." -ForegroundColor Yellow

    # Create the YAML content as a string with proper escaping
    $yamlContent = "services:`n"
    $yamlContent += "  - type: web`n"
    $yamlContent += "    name: testweaver-ai-pwa`n"
    $yamlContent += "    env: python`n"
    $yamlContent += "    plan: free`n"
    $yamlContent += "    buildCommand: pip install -r requirements.txt`n"
    $yamlContent += "    startCommand: python app.py`n"
    $yamlContent += "    autoDeploy: false`n"
    $yamlContent += "    healthCheckPath: /health`n"
    $yamlContent += "    envVars:`n"
    $yamlContent += "      - key: FLASK_ENV`n"
    $yamlContent += "        value: production`n"
    $yamlContent += "      - key: FLASK_SECRET_KEY`n"
    $yamlContent += "        generateValue: true"

    $yamlContent | Out-File -FilePath "render.yaml" -Encoding UTF8

    Write-Host "render.yaml created" -ForegroundColor Green

    # Check git repository
    if (!(Test-Path ".git")) {
        Write-Host "Initializing git repository..." -ForegroundColor Yellow
        git init
        git add .
        git commit -m "Initial commit: TestWeaver.AI PWA"
    }

    Write-Host ""
    Write-Host "Manual Steps for Render Deployment:" -ForegroundColor Yellow
    Write-Host "===================================" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "1. Push to GitHub:" -ForegroundColor White
    Write-Host "   git remote add origin https://github.com/YOUR_USERNAME/testweaver-ai.git" -ForegroundColor Gray
    Write-Host "   git push -u origin main" -ForegroundColor Gray
    Write-Host ""
    Write-Host "2. Sign up at Render.com (if not already)" -ForegroundColor White
    Write-Host "   Go to: https://render.com" -ForegroundColor Blue
    Write-Host ""
    Write-Host "3. Connect GitHub Repository:" -ForegroundColor White
    Write-Host "   Click 'New' -> 'Blueprint'" -ForegroundColor Gray
    Write-Host "   Connect your GitHub repo" -ForegroundColor Gray
    Write-Host "   Select 'render.yaml' as config file" -ForegroundColor Gray
    Write-Host ""
    Write-Host "4. Configure Service:" -ForegroundColor White
    Write-Host "   Service Name: testweaver-ai-pwa" -ForegroundColor Gray
    Write-Host "   Runtime: Python" -ForegroundColor Gray
    Write-Host "   Build Command: pip install -r requirements.txt" -ForegroundColor Gray
    Write-Host "   Start Command: python app.py" -ForegroundColor Gray
    Write-Host ""
    Write-Host "5. Deploy:" -ForegroundColor White
    Write-Host "   Click 'Create Web Service'" -ForegroundColor Gray
    Write-Host "   Wait for deployment to complete" -ForegroundColor Gray
    Write-Host "   Get your .onrender.com URL" -ForegroundColor Gray
    Write-Host ""
    Write-Host "6. Test PWA:" -ForegroundColor White
    Write-Host "   Visit your Render URL" -ForegroundColor Gray
    Write-Host "   Install the PWA" -ForegroundColor Gray
    Write-Host "   Test offline functionality" -ForegroundColor Gray
}

# Main menu
Write-Host ""
Write-Host "Choose your deployment option:" -ForegroundColor Cyan
Write-Host "1. Railway (Recommended - Best free tier)" -ForegroundColor Green
Write-Host "2. Render (Good alternative)" -ForegroundColor Blue
Write-Host "3. Show deployment guide only" -ForegroundColor Yellow
Write-Host ""

$choice = Read-Host "Enter your choice (1-3)"

switch ($choice) {
    "1" {
        Deploy-ToRailway
    }
    "2" {
        Deploy-ToRender
    }
    "3" {
        Write-Host "Opening deployment guide..." -ForegroundColor Yellow
        # Open the deployment guide
        if (Test-Path "FREE_HOSTING_GUIDE.md") {
            Start-Process "FREE_HOSTING_GUIDE.md"
        }
    }
    default {
        Write-Host "Invalid choice. Please run the script again." -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "Tips:" -ForegroundColor Cyan
Write-Host "Railway has the best free tier with PostgreSQL included" -ForegroundColor White
Write-Host "All platforms provide automatic HTTPS (required for PWA)" -ForegroundColor White
Write-Host "Check FREE_HOSTING_GUIDE.md for detailed instructions" -ForegroundColor White
Write-Host "Test PWA installation on your deployment URL" -ForegroundColor White
Write-Host ""
Write-Host "Happy deploying!" -ForegroundColor Green
