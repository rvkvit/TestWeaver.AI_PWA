# TestWeaver.AI 🤖

**Enterprise-Ready AI-Powered Test Case Generation & Automation Platform**

TestWeaver.AI is a comprehensive Flask-based web application that transforms user stories into complete test automation suites using multiple AI providers. Built with enterprise features including authentication, session management, and professional UI/UX.

## 🚀 Key Features

### 🔐 **Professional Authentication System**
- Secure login/logout functionality
- Session-based user management
- Professional launch page with branding
- Protected routes and user state persistence

### 🤖 **Multi-Provider AI Integration**
- **DeepSeek** (Default) - Free tier via OpenRouter
- **Azure OpenAI** - Enterprise Azure integration
- **ChatGPT API** - Direct OpenAI API access
- **Grok API** - X.AI integration
- Fallback to mock data if AI unavailable

### 📋 **Complete Test Generation Workflow**
- **Test Scenarios**: AI-generated from user stories
- **Test Cases**: Detailed step-by-step test procedures
- **Robot Framework Scripts**: Automated browser testing code
- **Traceability Matrix**: Requirements-to-tests mapping
- **Multiple Test Types**: Unit, Integration, E2E, Performance, Accessibility

### 💼 **Enterprise-Ready Features**
- Multi-page professional workflow
- Session persistence across navigation
- Individual and bulk download options
- Comprehensive logging and error handling
- Responsive Bootstrap UI with custom branding
- Real-time progress tracking and status updates

## 📁 Project Structure

```
TestWeaver.AI/
├── app.py                    # Main Flask application (1,700+ lines)
├── requirements.txt          # Production dependencies
├── .env                      # Environment configuration
├── README.md                # This documentation
├── logo.html                # SVG logo component
├── templates/               # HTML templates
│   ├── launch.html          # Login/authentication page
│   ├── index.html           # Main dashboard
│   ├── scenarios.html       # Test scenarios generation
│   ├── testcases.html       # Test cases generation
│   ├── automation.html      # Robot Framework automation
│   ├── results.html         # Results and downloads
│   └── logout.html          # Logout confirmation
├── static/                  # Static assets
│   └── style.css           # Custom styling
└── generated/              # Generated test artifacts (auto-created)
```

## 📦 Installation & Setup

### Prerequisites

- **Python 3.7+**
- **AI Provider API Key** (DeepSeek via OpenRouter recommended for free tier)
- **Modern web browser**

### Quick Start (5 minutes)

1. **Clone and navigate to project:**
   ```bash
   git clone <repository-url>
   cd TestWeaver.AI
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment:**
   ```bash
   # Copy and edit .env file
   cp .env.example .env
   
   # Add your API keys
   OPENAI_API_KEY=your_openrouter_api_key_here
   FLASK_SECRET_KEY=your_secure_secret_key_here
   ```

4. **Run the application:**
   ```bash
   python app.py
   ```

5. **Access the application:**
   - Open browser to `http://localhost:5000`
   - Use demo credentials or create account on launch page

## 🔧 Configuration

### Environment Variables (.env)

```bash
# Required: AI Provider API Key (OpenRouter for DeepSeek)
OPENAI_API_KEY=your_openrouter_api_key_here

# Required: Flask session security
FLASK_SECRET_KEY=your_secure_random_secret_key

# Optional: Custom configuration
FLASK_DEBUG=False
FLASK_PORT=5000
```

### AI Provider Setup

#### DeepSeek (Recommended - Free Tier)
1. Sign up at [OpenRouter.ai](https://openrouter.ai)
2. Get free API key
3. Set `OPENAI_API_KEY` in `.env`
4. Select "DeepSeek" in application (default)

#### Other Providers
- **Azure OpenAI**: Configure endpoint, API key, and deployment
- **ChatGPT API**: Direct OpenAI API credentials
- **Grok API**: X.AI API access

## 🎯 User Workflow

### Step 1: Authentication
- Access launch page at `http://localhost:5000`
- Login with credentials or use demo account
- Redirected to main dashboard

### Step 2: User Story Input
- Enter user story and acceptance criteria
- Select AI provider and configure if needed
- Choose test types (Unit, E2E, Performance, etc.)

### Step 3: Generate Test Scenarios
- AI generates comprehensive test scenarios

### Step 4: Generate Test Cases
- Convert scenarios to detailed test cases
- Include steps, expected results, and priorities

### Step 5: Generate Automation
- Create Robot Framework automation scripts
- Browser-based testing with modern libraries
- Download individual scripts or complete suite

### Step 6: Results & Downloads
- View traceability matrix
- Download individual artifacts (JSON, Robot files)
- Bulk download all artifacts as ZIP
- Session data persists across navigation

## 🛠️ Technical Architecture

### Backend (Flask)
- **Authentication**: Session-based with secure cookies
- **Session Management**: File-based persistence with atomic writes
- **AI Integration**: Multi-provider client factory pattern
- **Error Handling**: Comprehensive logging and fallback mechanisms
- **API Endpoints**: RESTful design with JSON responses

### Frontend (Bootstrap + Vanilla JS)
- **Responsive Design**: Mobile-first Bootstrap framework
- **Progressive Enhancement**: Works without JavaScript
- **Real-time Updates**: AJAX for dynamic content loading
- **Professional UI**: Custom branding and modern design patterns

### Generated Artifacts
- **Test Scenarios**: Structured JSON with metadata
- **Test Cases**: Detailed procedures with traceability
- **Robot Scripts**: Browser automation with modern libraries
- **Traceability Matrix**: Requirements mapping and coverage

## 📊 Supported Test Types

| Type | Description | Generated Artifacts |
|------|-------------|-------------------|
| **Unit** | Component-level testing | Individual function tests |
| **Integration** | System integration testing | API and service tests |
| **End-to-End** | Complete user workflows | Browser automation scripts |
| **Performance** | Load and stress testing | Performance test scenarios |
| **Accessibility** | WCAG compliance testing | Accessibility test cases |
| **Cross-browser** | Multi-browser compatibility | Browser-specific test suites |

## 🔍 API Endpoints

### Authentication
- `GET /` - Root redirect based on auth status
- `GET /launch` - Login/authentication page
- `POST /login` - Handle user authentication
- `POST /logout` - Handle user logout

### Workflow Pages
- `GET /dashboard` - Main user story input
- `GET /scenarios` - Test scenarios generation
- `GET /testcases` - Test cases generation  
- `GET /automation` - Robot Framework automation
- `GET /results` - Results and downloads

### API Operations
- `POST /generate-scenarios` - Generate test scenarios
- `POST /generate-testcases` - Generate test cases
- `POST /generate-automation` - Generate Robot scripts
- `GET /session-data` - Get current session data
- `POST /reset` - Reset current session

### Downloads
- `GET /download-scenarios` - Download scenarios JSON
- `GET /download-testcases` - Download test cases JSON
- `GET /download-scripts` - Download Robot scripts ZIP
- `GET /download-all` - Download complete artifact ZIP

## 🚀 Deployment

### Local Development
```bash
python app.py
# Access at http://localhost:5000
```

### Production Deployment
```bash
# Using Gunicorn
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Using Docker
docker build -t testweaver-ai .
docker run -p 5000:5000 testweaver-ai
```

### Environment Setup
- Set `FLASK_SECRET_KEY` to secure random value
- Configure AI provider API keys
- Set up proper logging and monitoring
- Use HTTPS in production

## 🧪 Testing

### Manual Testing
1. Run application locally
2. Test complete workflow with sample user story
3. Verify all download functions
4. Test AI provider switching
5. Validate session persistence

### Sample User Story
```
As a user, I want to login to my account so that I can access my personal dashboard.

Acceptance Criteria:
- User can enter email and password
- System validates credentials
- Successful login redirects to dashboard
- Failed login shows error message
- Session persists across page navigation
```

## 🔧 Troubleshooting

### Common Issues

**AI Generation Fails**
- Check API key configuration
- Verify internet connection
- Try different AI provider
- Check API rate limits

**Session Data Lost**
- Ensure `FLASK_SECRET_KEY` is set
- Check file permissions in project directory
- Verify session timeout settings

**Download Issues**
- Check `generated/` directory permissions
- Verify sufficient disk space
- Try individual downloads before bulk

**Authentication Problems**
- Clear browser cookies
- Check session configuration
- Verify secret key consistency

### Debug Mode
```bash
# Enable debug logging
export FLASK_DEBUG=True
python app.py
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 👨‍💻 Application Designers

**TestWeaver.AI** was designed and developed by:

- **Anoop Tiwari** - [Anoop1.t@tcs.com](mailto:Anoop1.t@tcs.com)  emp id: 462977
- **Rovin Krishnia** - [rovin.krishnia@tcs.com](mailto:rovin.krishnia@tcs.com) emp id: 2519516

*Enterprise AI Solutions Team - Tata Consultancy Services*

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **OpenRouter.ai** for free DeepSeek API access
- **Robot Framework** community for automation libraries
- **Bootstrap** for responsive UI framework
- **Flask** community for excellent documentation

## 📞 Support

For issues, questions, or contributions:
- Create GitHub issue for bugs
- Submit feature requests via issues
- Check existing documentation first
- Provide detailed error logs when reporting issues

---

