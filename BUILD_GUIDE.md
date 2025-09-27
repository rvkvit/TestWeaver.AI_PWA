# TestWeaver.AI - Detailed Build & Deployment Guide

## 🚀 Quick Start (5 Minutes)

### Prerequisites Check
```bash
# Check Python version (3.8+ required)
python --version

# Check pip installation
pip --version

# Verify git (for cloning)
git --version
```

### One-Command Setup
```bash
# Navigate to project directory
cd "/home/labuser/Desktop/Project/ai-openhack-2025/Windsurf Vibe Coding/TestWeaver.AI"

# Install dependencies
pip install -r requirements.txt

# Set up environment (copy and edit)
cp .env.example .env || echo "FLASK_SECRET_KEY=dev-secret-key-change-in-production" > .env
echo "OPENAI_API_KEY=your-openrouter-api-key-here" >> .env

# Run the application
python app.py
```

**🎉 Application will be running at: http://localhost:5000**

---

## 📋 Detailed Build Instructions

### Step 1: Environment Setup

#### Python Environment (Recommended: Virtual Environment)
```bash
# Create virtual environment
python -m venv testweaver_env

# Activate virtual environment
# On Linux/Mac:
source testweaver_env/bin/activate
# On Windows:
# testweaver_env\Scripts\activate

# Verify activation
which python  # Should show virtual environment path
```

#### Install Dependencies
```bash
# Install from requirements.txt
pip install -r requirements.txt

# Verify installation
pip list
```

**Expected packages:**
- Flask==2.3.3
- openai==1.3.0  
- python-dotenv==1.0.0

### Step 2: Configuration

#### Environment Variables Setup
```bash
# Create .env file
touch .env

# Add required variables
cat << EOF > .env
# Flask Configuration
FLASK_SECRET_KEY=your-super-secret-key-change-this-in-production
FLASK_ENV=development
FLASK_DEBUG=1

# AI Provider Configuration
OPENAI_API_KEY=your-openrouter-api-key-here

# Optional: Additional AI Providers
AZURE_OPENAI_API_KEY=your-azure-openai-key
CHATGPT_API_KEY=your-direct-openai-key
GROK_API_KEY=your-xai-grok-key

# Session Configuration
SESSION_PERMANENT=True
SESSION_LIFETIME=3600
EOF
```

#### API Key Configuration

**Option 1: Free DeepSeek via OpenRouter (Recommended)**
1. Visit https://openrouter.ai/
2. Sign up for free account
3. Get API key from dashboard
4. Add to .env: `OPENAI_API_KEY=sk-or-v1-...`

**Option 2: Direct AI Provider APIs**
- **Azure OpenAI**: Get key from Azure portal
- **ChatGPT**: Get key from OpenAI platform
- **Grok**: Get key from X.AI platform

### Step 3: Directory Structure Verification
```bash
# Verify project structure
ls -la

# Expected structure:
# app.py (main application)
# requirements.txt
# .env (your configuration)
# templates/ (HTML templates)
# static/ (CSS/JS files)
# generated/ (will be created automatically)
```

### Step 4: Application Launch

#### Development Mode
```bash
# Standard Flask development server
python app.py

# Alternative: Using Flask CLI
export FLASK_APP=app.py
flask run

# With specific host/port
python app.py --host=0.0.0.0 --port=5000
```

#### Production Mode
```bash
# Install production server
pip install gunicorn

# Run with Gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# With logging
gunicorn -w 4 -b 0.0.0.0:5000 --access-logfile - --error-logfile - app:app
```

---

## 🔧 Advanced Configuration

### Database Configuration (Optional)
```python
# For future database integration
# Add to app.py if needed:
import sqlite3
from flask_sqlalchemy import SQLAlchemy

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///testweaver.db'
db = SQLAlchemy(app)
```

### Logging Configuration
```python
# Enhanced logging setup (already in app.py)
import logging
from logging.handlers import RotatingFileHandler

if not app.debug:
    file_handler = RotatingFileHandler('logs/testweaver.log', maxBytes=10240, backupCount=10)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
```

### Security Configuration
```python
# Production security settings
app.config.update(
    SESSION_COOKIE_SECURE=True,  # HTTPS only
    SESSION_COOKIE_HTTPONLY=True,  # No JavaScript access
    SESSION_COOKIE_SAMESITE='Lax',  # CSRF protection
)
```

---

## 🐳 Docker Deployment

### Dockerfile
```dockerfile
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create directories for generated files
RUN mkdir -p generated/scenarios generated/testcases generated/scripts generated/downloads

# Set environment variables
ENV FLASK_ENV=production
ENV PYTHONPATH=/app

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# Run application
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "--timeout", "120", "app:app"]
```

### Docker Compose
```yaml
version: '3.8'

services:
  testweaver:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
      - FLASK_SECRET_KEY=${FLASK_SECRET_KEY}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    volumes:
      - ./generated:/app/generated
      - ./logs:/app/logs
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - testweaver
    restart: unless-stopped
```

### Build and Run
```bash
# Build Docker image
docker build -t testweaver-ai .

# Run container
docker run -d \
  --name testweaver \
  -p 5000:5000 \
  -e FLASK_SECRET_KEY=your-secret-key \
  -e OPENAI_API_KEY=your-api-key \
  -v $(pwd)/generated:/app/generated \
  testweaver-ai

# Using Docker Compose
docker-compose up -d
```

---

## ☁️ Cloud Deployment

### AWS Deployment (Elastic Beanstalk)

#### 1. Prepare Application
```bash
# Create application.py (EB requirement)
cp app.py application.py

# Create .ebextensions/python.config
mkdir .ebextensions
cat << EOF > .ebextensions/python.config
option_settings:
  aws:elasticbeanstalk:container:python:
    WSGIPath: application.py
  aws:elasticbeanstalk:application:environment:
    FLASK_ENV: production
EOF
```

#### 2. Deploy to EB
```bash
# Install EB CLI
pip install awsebcli

# Initialize EB application
eb init testweaver-ai

# Create environment and deploy
eb create testweaver-prod
eb deploy
```

### Azure Deployment (App Service)

#### 1. Azure CLI Setup
```bash
# Install Azure CLI
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash

# Login to Azure
az login

# Create resource group
az group create --name testweaver-rg --location eastus

# Create App Service plan
az appservice plan create \
  --name testweaver-plan \
  --resource-group testweaver-rg \
  --sku B1 \
  --is-linux
```

#### 2. Deploy Application
```bash
# Create web app
az webapp create \
  --resource-group testweaver-rg \
  --plan testweaver-plan \
  --name testweaver-ai \
  --runtime "PYTHON|3.9"

# Configure startup command
az webapp config set \
  --resource-group testweaver-rg \
  --name testweaver-ai \
  --startup-file "gunicorn -w 4 -b 0.0.0.0:8000 app:app"

# Deploy code
az webapp deployment source config-zip \
  --resource-group testweaver-rg \
  --name testweaver-ai \
  --src testweaver-ai.zip
```

### Google Cloud Platform (Cloud Run)

#### 1. Prepare for Cloud Run
```bash
# Create cloudbuild.yaml
cat << EOF > cloudbuild.yaml
steps:
- name: 'gcr.io/cloud-builders/docker'
  args: ['build', '-t', 'gcr.io/\$PROJECT_ID/testweaver-ai', '.']
- name: 'gcr.io/cloud-builders/docker'
  args: ['push', 'gcr.io/\$PROJECT_ID/testweaver-ai']
- name: 'gcr.io/cloud-builders/gcloud'
  args: ['run', 'deploy', 'testweaver-ai', 
         '--image', 'gcr.io/\$PROJECT_ID/testweaver-ai', 
         '--platform', 'managed', 
         '--region', 'us-central1']
EOF
```

#### 2. Deploy to Cloud Run
```bash
# Build and deploy
gcloud builds submit --config cloudbuild.yaml

# Set environment variables
gcloud run services update testweaver-ai \
  --set-env-vars FLASK_SECRET_KEY=your-secret-key \
  --set-env-vars OPENAI_API_KEY=your-api-key
```

---

## 🧪 Testing & Validation

### Automated Testing Setup
```bash
# Install testing dependencies
pip install pytest pytest-flask pytest-cov

# Create test directory
mkdir tests
```

### Basic Test Suite
```python
# tests/test_app.py
import pytest
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_health_endpoint(client):
    """Test health check endpoint"""
    rv = client.get('/health')
    assert rv.status_code == 200
    assert b'healthy' in rv.data

def test_launch_page(client):
    """Test launch page loads"""
    rv = client.get('/launch')
    assert rv.status_code == 200
    assert b'TestWeaver.AI' in rv.data

def test_authentication_required(client):
    """Test that protected routes require authentication"""
    rv = client.get('/')
    assert rv.status_code == 302  # Redirect to login
```

### Run Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test
pytest tests/test_app.py::test_health_endpoint
```

### Load Testing
```bash
# Install load testing tool
pip install locust

# Create locustfile.py
cat << EOF > locustfile.py
from locust import HttpUser, task, between

class TestWeaverUser(HttpUser):
    wait_time = between(1, 3)
    
    @task
    def health_check(self):
        self.client.get("/health")
    
    @task
    def launch_page(self):
        self.client.get("/launch")
EOF

# Run load test
locust -f locustfile.py --host=http://localhost:5000
```

---

## 🔍 Monitoring & Maintenance

### Application Monitoring
```python
# Add to app.py for monitoring
from flask import g
import time

@app.before_request
def before_request():
    g.start_time = time.time()

@app.after_request
def after_request(response):
    total_time = time.time() - g.start_time
    app.logger.info(f'Request took {total_time:.2f}s')
    return response
```

### Health Checks
```bash
# Basic health check
curl http://localhost:5000/health

# Detailed health check with timing
curl -w "Time: %{time_total}s\n" http://localhost:5000/health
```

### Log Management
```bash
# View application logs
tail -f logs/testweaver.log

# Search for errors
grep ERROR logs/testweaver.log

# Monitor real-time logs
tail -f logs/testweaver.log | grep -E "(ERROR|WARNING)"
```

### Performance Monitoring
```python
# Add performance monitoring
import psutil
import os

@app.route('/metrics')
def metrics():
    return {
        'cpu_percent': psutil.cpu_percent(),
        'memory_percent': psutil.virtual_memory().percent,
        'disk_usage': psutil.disk_usage('/').percent,
        'process_id': os.getpid()
    }
```

---

## 🚨 Troubleshooting Guide

### Common Issues and Solutions

#### 1. Application Won't Start
```bash
# Check Python version
python --version  # Must be 3.8+

# Check dependencies
pip list | grep -E "(Flask|openai|python-dotenv)"

# Check for port conflicts
lsof -i :5000
# Kill conflicting process: kill -9 <PID>
```

#### 2. AI Generation Fails
```bash
# Check API key configuration
grep OPENAI_API_KEY .env

# Test API connectivity
curl -H "Authorization: Bearer $OPENAI_API_KEY" \
     https://openrouter.ai/api/v1/models
```

#### 3. Session Issues
```bash
# Check session directory permissions
ls -la flask_session/

# Clear session data
rm -rf flask_session/*

# Check Flask secret key
grep FLASK_SECRET_KEY .env
```

#### 4. Template Errors
```bash
# Verify template directory
ls -la templates/

# Check template syntax
python -c "from jinja2 import Template; Template(open('templates/index.html').read())"
```

#### 5. Static Files Not Loading
```bash
# Check static directory
ls -la static/

# Verify file permissions
chmod 644 static/*
```

### Debug Mode
```bash
# Enable debug mode
export FLASK_DEBUG=1
export FLASK_ENV=development
python app.py
```

### Performance Issues
```bash
# Check system resources
htop

# Monitor Python process
ps aux | grep python

# Check disk space
df -h
```

---

## 📚 Additional Resources

### Documentation Links
- [Flask Documentation](https://flask.palletsprojects.com/)
- [OpenAI API Documentation](https://platform.openai.com/docs)
- [OpenRouter Documentation](https://openrouter.ai/docs)
- [Bootstrap Documentation](https://getbootstrap.com/docs/)

### Community Support
- [Flask Community](https://discord.gg/flask)
- [Python Discord](https://discord.gg/python)
- [Stack Overflow](https://stackoverflow.com/questions/tagged/flask)

### Development Tools
- [VS Code Flask Extension](https://marketplace.visualstudio.com/items?itemName=ms-python.flask)
- [Postman Collection](https://www.postman.com/) for API testing
- [Flask-DebugToolbar](https://flask-debugtoolbar.readthedocs.io/) for debugging

---

## 🎯 Next Steps

### Immediate Actions
1. ✅ Complete environment setup
2. ✅ Test basic functionality
3. ✅ Configure AI provider
4. ✅ Run sample workflow

### Short-term Enhancements
- [ ] Set up monitoring and logging
- [ ] Configure production deployment
- [ ] Implement automated testing
- [ ] Add performance optimization

### Long-term Roadmap
- [ ] Database integration
- [ ] API development
- [ ] Team collaboration features
- [ ] Advanced AI capabilities

---

*This build guide ensures successful deployment of TestWeaver.AI in any environment. For additional support, refer to the main documentation or contact the development team.*
