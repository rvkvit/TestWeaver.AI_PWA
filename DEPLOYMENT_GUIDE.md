# TestWeaver.AI - Azure OpenAI Deployment Guide

## 🎉 Upgrade Complete!

Your TestWeaver.AI application has been successfully upgraded with:
- **Azure OpenAI integration** with Managed Identity authentication
- **Enhanced UI** with edit/delete functionality for scenarios and test cases
- **Modern design** using Tailwind CSS
- **Improved user experience** with real-time feedback

## 🚀 Quick Start

### 1. Environment Setup
Copy the example environment file and configure your Azure OpenAI settings:

```bash
copy .env.example .env
```

Update `.env` with your Azure OpenAI details:
```env
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_MODEL=gpt-5-mini
AZURE_OPENAI_DEPLOYMENT=gpt-5-mini-test
AZURE_OPENAI_API_VERSION=2024-12-01-preview
FLASK_SECRET_KEY=your-secret-key-here
```

### 2. Install Dependencies
```bash
# Activate virtual environment
.venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

### 3. Run the Application
```bash
python app.py
```

The application will start on `http://localhost:5000`

## 🔐 Authentication

Use these demo credentials to access the application:
- **Email**: demo@testweaver.ai
- **Password**: demo2024

Or admin access:
- **Email**: admin@testweaver.ai
- **Password**: admin2024

## ✨ New Features

### Enhanced Test Scenario Management
- **Edit Scenarios**: Click the pencil icon to modify any scenario
- **Delete Scenarios**: Individual or bulk delete with checkboxes
- **Real-time Updates**: Changes are saved automatically
- **Visual Feedback**: Modern UI with status notifications

### Enhanced Test Case Management
- **Edit Test Cases**: Comprehensive editing with dynamic test steps
- **Manage Test Steps**: Add/remove steps during editing
- **Delete Test Cases**: Individual or bulk delete functionality
- **Export Options**: Download test cases as JSON

### Azure OpenAI Integration
- **Managed Identity**: Secure authentication without API keys
- **Single Provider**: Simplified architecture using only Azure OpenAI
- **Environment Configuration**: Easy setup through `.env` file
- **Error Handling**: Robust error handling for Azure scenarios

## 🔧 Configuration Details

### Azure OpenAI Setup
1. **Create Azure OpenAI Resource**: In your Azure portal
2. **Configure Managed Identity**: Enable system-assigned managed identity
3. **Grant Permissions**: Assign "Cognitive Services OpenAI User" role
4. **Deploy Model**: Deploy your chosen model (e.g., gpt-5-mini)
5. **Update Environment**: Configure `.env` with your details

### Application Configuration
- **AZURE_OPENAI_ENDPOINT**: Your Azure OpenAI resource endpoint
- **AZURE_OPENAI_MODEL**: The model name you want to use
- **AZURE_OPENAI_DEPLOYMENT**: Your specific deployment name
- **AZURE_OPENAI_API_VERSION**: API version (2024-12-01-preview recommended)
- **FLASK_SECRET_KEY**: Secret key for Flask sessions (change in production)

## 📁 File Structure

```
TestWeaver.AI/
├── app.py                          # Main application (Azure OpenAI integrated)
├── app_backup.py                   # Original application backup
├── requirements.txt                # Updated dependencies
├── .env.example                    # Environment configuration template
├── .env                           # Your environment configuration
├── test_app.py                    # Application test script
├── static/
│   └── js/
│       ├── scenario-management.js # Scenario edit/delete functionality
│       ├── testcase-management.js # Test case edit/delete functionality
│       └── error-handler.js       # Error handling utilities
├── templates/
│   ├── scenarios.html             # Enhanced scenarios page
│   ├── testcases.html             # Enhanced test cases page
│   └── ...                        # Other templates
└── generated/                     # Generated content storage
```

## 🧪 Testing

### Test Application Import
```bash
python test_app.py
```

This will verify:
- ✅ Application imports correctly
- ✅ Azure OpenAI client initialization
- ✅ Configuration validation

### Test Web Interface
1. Start the application: `python app.py`
2. Navigate to `http://localhost:5000`
3. Login with demo credentials
4. Test the complete workflow:
   - Generate scenarios from user stories
   - Edit/delete scenarios using the enhanced UI
   - Generate test cases from scenarios
   - Edit/delete test cases using the enhanced UI
   - Export generated content

## 🔍 Troubleshooting

### Common Issues

#### 1. Azure OpenAI Connection Failed
- **Check**: Managed Identity configuration
- **Verify**: Azure OpenAI resource permissions
- **Confirm**: Endpoint URL and deployment name in `.env`

#### 2. Import Errors
- **Solution**: Install dependencies with `pip install -r requirements.txt`
- **Check**: Virtual environment is activated

#### 3. UI Not Loading Properly
- **Check**: JavaScript files are accessible
- **Verify**: Templates are updated correctly
- **Clear**: Browser cache and reload

#### 4. Edit/Delete Not Working
- **Check**: JavaScript console for errors
- **Verify**: API endpoints are responding
- **Test**: Network connectivity

### Debug Mode
Enable debug mode in `.env`:
```env
FLASK_DEBUG=True
```

This provides detailed error messages and auto-reload during development.

## 🚀 Production Deployment

### Security Checklist
- [ ] Set `FLASK_DEBUG=False`
- [ ] Use strong `FLASK_SECRET_KEY`
- [ ] Configure proper Azure RBAC permissions
- [ ] Enable HTTPS
- [ ] Set up proper logging
- [ ] Configure rate limiting

### Performance Optimization
- [ ] Use production WSGI server (e.g., Gunicorn)
- [ ] Configure caching
- [ ] Optimize database queries
- [ ] Monitor Azure OpenAI usage

## 📊 Monitoring

### Application Health
- Health check endpoint: `GET /health`
- Returns Azure OpenAI connection status
- Monitor application logs for errors

### Azure OpenAI Usage
- Monitor token usage in Azure portal
- Set up usage alerts
- Track API response times

## 🆘 Support

### Getting Help
1. **Check Logs**: Review application logs for detailed error information
2. **Test Connection**: Use the test script to verify Azure OpenAI connectivity
3. **Verify Configuration**: Double-check `.env` file settings
4. **Azure Portal**: Check Azure OpenAI resource status and permissions

### Common Solutions
- **Authentication Issues**: Verify Managed Identity configuration
- **Model Errors**: Confirm deployment name and model availability
- **UI Issues**: Clear browser cache and check JavaScript console

---

## 🎊 Congratulations!

Your TestWeaver.AI application is now powered exclusively by Azure OpenAI with enhanced user interface capabilities. The application provides:

- **Secure Authentication**: Managed Identity integration
- **Enhanced User Experience**: Modern UI with edit/delete functionality
- **Improved Workflow**: Streamlined test generation process
- **Better Performance**: Simplified architecture with single AI provider

**Ready to generate amazing test scenarios and cases with Azure OpenAI! 🚀**
