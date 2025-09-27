# TestWeaver.AI - Free Hosting Deployment Guide

## 🚀 Best Free Hosting Options for TestWeaver.AI

### 1. **Railway** (Recommended ⭐)
**Free Tier**: 512MB RAM, shared CPU, $5/month for Pro
**Why**: Excellent for Flask apps, easy deployment, great dashboard

#### **Railway Deployment Steps:**
```bash
# 1. Sign up at https://railway.app
# 2. Install Railway CLI
curl -fsSL https://railway.app/install.sh | sh

# 3. Login and create project
railway login
railway init

# 4. Add PostgreSQL (optional, for production data)
railway add postgresql

# 5. Deploy
railway up

# 6. Get your app URL
railway domain
```

#### **Railway Benefits:**
- ✅ Free PostgreSQL database
- ✅ Custom domains supported
- ✅ Automatic HTTPS
- ✅ Great performance
- ✅ Easy scaling
- ✅ GitHub integration

---

### 2. **Render** (Great Alternative)
**Free Tier**: 512MB RAM, shared CPU, good for small apps
**Why**: Simple deployment, good free tier

#### **Render Deployment Steps:**
```bash
# 1. Sign up at https://render.com
# 2. Connect your GitHub repository
# 3. Create new Web Service
# 4. Set build command: pip install -r requirements.txt
# 5. Set start command: python app.py
# 6. Deploy automatically on git push
```

#### **Render Benefits:**
- ✅ Free PostgreSQL available
- ✅ Custom domains
- ✅ Automatic HTTPS
- ✅ GitHub integration
- ✅ Good performance

---

### 3. **Fly.io** (Good Option)
**Free Tier**: 256MB RAM, limited hours
**Why**: Modern platform, good for Python apps

#### **Fly.io Deployment Steps:**
```bash
# 1. Sign up at https://fly.io
# 2. Install flyctl
curl -L https://fly.io/install.sh | sh

# 3. Login
fly auth login

# 4. Launch app
fly launch

# 5. Deploy
fly deploy
```

---

## 🛠️ **Quick Setup Scripts**

### **Railway Setup (Recommended):**
```bash
#!/bin/bash
echo "🚀 Setting up Railway deployment for TestWeaver.AI"

# Install Railway CLI
curl -fsSL https://railway.app/install.sh | sh

# Login
railway login

# Initialize project
railway init --name testweaver-ai

# Add database
railway add postgresql

# Deploy
railway up

echo "✅ Deployment complete!"
echo "🌐 Your app URL: $(railway domain)"
```

### **Render Setup:**
```bash
#!/bin/bash
echo "🚀 Setting up Render deployment for TestWeaver.AI"

# Create render.yaml
cat > render.yaml << 'EOF'
services:
  - type: web
    name: testweaver-ai
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: python app.py
    autoDeploy: false
    healthCheckPath: /health
EOF

echo "✅ render.yaml created"
echo "📝 Next steps:"
echo "1. Push to GitHub"
echo "2. Connect repo to Render"
echo "3. Deploy web service"
```

## 📋 **Pre-Deployment Checklist**

### **Required Files:**
- [ ] `app.py` (your Flask application)
- [ ] `requirements.txt` (Python dependencies)
- [ ] `static/` folder (PWA assets)
- [ ] `templates/` folder (HTML templates)
- [ ] `generated/` folder (for file storage)

### **Environment Variables:**
Create a `.env` file or set these in your hosting platform:
```bash
FLASK_SECRET_KEY=your-secret-key-here
AZURE_OPENAI_ENDPOINT=https://your-azure-endpoint.openai.azure.com/
AZURE_OPENAI_MODEL=gpt-4
AZURE_OPENAI_DEPLOYMENT=gpt-4
AZURE_OPENAI_API_VERSION=2024-02-15-preview
```

### **PWA Requirements:**
- [ ] HTTPS enabled (automatic on most platforms)
- [ ] manifest.json accessible
- [ ] Service worker registered
- [ ] Icons in multiple sizes

## 🚀 **Step-by-Step Deployment**

### **Option 1: Railway (Easiest)**

1. **Sign up**: Go to https://railway.app and create account
2. **Install CLI**: Run the Railway setup script above
3. **Initialize project**:
   ```bash
   railway init --name testweaver-ai
   ```
4. **Add database** (optional):
   ```bash
   railway add postgresql
   ```
5. **Deploy**:
   ```bash
   railway up
   ```
6. **Get URL**:
   ```bash
   railway domain
   ```

### **Option 2: Render**

1. **Sign up**: Go to https://render.com
2. **Connect GitHub**: Link your repository
3. **Create Web Service**:
   - Name: testweaver-ai
   - Runtime: Python
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python app.py`
4. **Set Environment Variables** (from your `.env` file)
5. **Deploy**: Push to GitHub to trigger deployment

### **Option 3: Fly.io**

1. **Sign up**: Go to https://fly.io
2. **Install flyctl**: Run the setup script
3. **Launch app**:
   ```bash
   fly launch --name testweaver-ai
   ```
4. **Deploy**:
   ```bash
   fly deploy
   ```

## 🌐 **Post-Deployment Steps**

### **1. Verify PWA Features**
```bash
# Test your deployed app
curl https://your-domain.com/static/manifest.json
curl https://your-domain.com/static/sw.js
```

### **2. Test Installation**
1. Open your app in Chrome/Edge
2. Look for install prompt (🔗 in address bar)
3. Install the app
4. Verify it works offline

### **3. Set Custom Domain (Optional)**
- **Railway**: `railway domain add yourdomain.com`
- **Render**: Add custom domain in dashboard
- **Fly.io**: `fly certs add yourdomain.com`

## 📊 **Free Tier Limitations**

| Platform | RAM | Storage | Bandwidth | Database |
|----------|-----|---------|-----------|----------|
| **Railway** | 512MB | 1GB | 100GB/month | ✅ PostgreSQL |
| **Render** | 512MB | Unlimited | Unlimited | ✅ PostgreSQL |
| **Fly.io** | 256MB | Limited | Limited | ❌ (Paid only) |
| **Heroku** | 512MB | Limited | Limited | ❌ (Paid only) |

## 🎯 **Recommended Choice: Railway**

**Why Railway?**
- ✅ Most generous free tier
- ✅ Easy deployment
- ✅ Great dashboard
- ✅ PostgreSQL included
- ✅ Excellent performance
- ✅ Custom domains
- ✅ GitHub integration

## 🆘 **Troubleshooting**

### **Common Issues:**

**HTTPS Not Working:**
- Ensure your platform provides SSL certificates
- Check if manifest.json is accessible via HTTPS

**PWA Install Not Showing:**
- Verify HTTPS is enabled
- Check browser console for errors
- Test on different devices

**App Not Starting:**
- Check logs: `railway logs` or Render dashboard
- Verify Python version compatibility
- Check environment variables

### **Get Help:**
- **Railway Discord**: https://discord.gg/railway
- **Render Community**: https://community.render.com
- **Stack Overflow**: Tag with [flask] [pwa] [railway]

## 🎉 **Success Checklist**

- [ ] App deployed successfully
- [ ] HTTPS working
- [ ] PWA install prompt appears
- [ ] App works offline
- [ ] All features functional
- [ ] Custom domain (optional)
- [ ] Shared with beta testers

---

**🚀 Your TestWeaver.AI is ready for the world!**

Choose Railway for the best free hosting experience, deploy in minutes, and start collecting beta user feedback! 🎊
