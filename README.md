# 🚀 LinkedIn Auto Responder

**Automate your LinkedIn engagement with AI-powered responses**

A professional LinkedIn automation tool that automatically detects mentions, generates context-aware responses using AI, and posts professional replies to maintain your professional presence.

## ✨ Features

- 🔍 **Smart Mention Detection**: Automatically finds when you're mentioned on LinkedIn
- 🧠 **AI-Powered Responses**: Generates professional replies using DeepSeek AI
- 📝 **Context-Aware**: Analyzes post content before responding
- ⚡ **Full Automation**: Complete workflow from detection to posting
- 🛡️ **Safety Features**: Dry-run mode, rate limiting, error handling
- 📊 **Comprehensive Logging**: Detailed logs for monitoring and debugging
- 🔧 **Configurable**: Customizable via environment variables
- 🔒 **Secure**: No password storage, only session tokens

## 🏗️ Project Architecture

### File Workflow (How Everything Works Together)

```
1. save_session.py → 2. main.py → 3. check_mentions.py → 4. fetch_post_context.py → 5. deepseek_client.py → 6. post_reply.py
```

#### **Phase 1: Session Setup**
- **`save_session.py`**: Opens browser for manual LinkedIn login, captures authentication data, saves session to `linkedin_state.json`

#### **Phase 2: Main Orchestration**
- **`main.py`**: The command center that coordinates all components, validates session, and manages the workflow

#### **Phase 3: Mention Detection**
- **`check_mentions.py`**: Scans LinkedIn notifications, identifies mentions of your profile, extracts post URLs

#### **Phase 4: Context Analysis**
- **`fetch_post_context.py`**: Visits mentioned posts, analyzes content and comments, builds context for AI

#### **Phase 5: AI Response Generation**
- **`deepseek_client.py`**: Connects to OpenRouter API, generates professional LinkedIn responses using DeepSeek AI

#### **Phase 6: Reply Posting**
- **`post_reply.py`**: Posts AI-generated responses to LinkedIn, verifies success, handles rate limiting

## 📁 File Descriptions

### Core Application Files

| File | Purpose | Key Functionality |
|------|---------|-------------------|
| **`main.py`** | Main orchestrator | Coordinates workflow, manages browser, handles errors |
| **`check_mentions.py`** | Mention detection | Finds LinkedIn mentions, extracts post URLs |
| **`fetch_post_context.py`** | Context analysis | Analyzes posts, gathers comments, builds context |
| **`deepseek_client.py`** | AI integration | Generates responses using DeepSeek AI via OpenRouter |
| **`post_reply.py`** | Reply posting | Posts responses to LinkedIn, verifies success |
| **`save_session.py`** | Session management | Handles LinkedIn login, saves authentication data |

### Configuration & Support Files

| File | Purpose | Key Functionality |
|------|---------|-------------------|
| **`config.py`** | Configuration | Manages settings, validates environment |
| **`setup.py`** | Installation | Automated setup and dependency installation |
| **`test_setup.py`** | Testing | Comprehensive system testing and validation |
| **`linkedin_state.json`** | Session storage | Stores LinkedIn authentication tokens |
| **`.env`** | Environment | API keys and configuration settings |
| **`requirements.txt`** | Dependencies | Required Python packages |

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Chrome browser
- LinkedIn account
- OpenRouter API key

### 1. Clone and Setup

```bash
# Clone the repository
git clone <your-repo-url>
cd LinkedinAutoResponder

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Get Your API Key

1. Visit [https://openrouter.ai/](https://openrouter.ai/)
2. Sign up and get your API key
3. Copy the key (starts with `sk-or-v1-`)

### 3. Configure Environment

```bash
# Copy the example file
cp env.example .env

# Edit .env and add your API key
nano .env
```

**Required in `.env`:**
```bash
OPENROUTER_KEY=sk-or-v1-your-actual-api-key-here
```

### 4. Setup LinkedIn Session

```bash
# This opens a browser for you to log into LinkedIn
python save_session.py

# Choose option 1: Save new session
# Log into LinkedIn in the browser window
# Wait for "Session saved successfully" message
```

### 5. Test the System

```bash
# Test with dry-run mode (no actual replies posted)
python main.py --dry-run

# If successful, go live
python main.py
```

## 🔧 Configuration Options

### Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `OPENROUTER_KEY` | OpenRouter API key for AI responses | - | ✅ Yes |
| `STORAGE_PATH` | LinkedIn session file path | `linkedin_state.json` | ❌ No |
| `BROWSER_HEADLESS` | Run browser in background | `false` | ❌ No |
| `MAX_NOTIFICATIONS` | Max notifications to check | `50` | ❌ No |
| `MAX_REPLIES` | Max replies per run | `10` | ❌ No |
| `LOG_LEVEL` | Logging level | `INFO` | ❌ No |

### Command Line Options

```bash
python main.py [OPTIONS]

Options:
  --dry-run              Simulate without posting actual replies
  --keywords KEYWORDS    Filter mentions by keywords (e.g., --keywords python ai)
  --max-replies N        Maximum replies to post per run
  --help                 Show help message
```

## 📊 How It Works

### 1. **Session Management**
- Manual login once via `save_session.py`
- Session data saved to `linkedin_state.json`
- Automatic authentication on subsequent runs

### 2. **Mention Detection**
- Scans LinkedIn notifications page
- Identifies mentions using multiple detection strategies
- Extracts post URLs and context

### 3. **Context Analysis**
- Visits each mentioned post
- Analyzes original content and recent comments
- Builds comprehensive context for AI

### 4. **AI Response Generation**
- Sends context to DeepSeek AI via OpenRouter
- Generates professional, LinkedIn-appropriate responses
- Maintains professional tone and etiquette

### 5. **Reply Posting**
- Navigates to the specific post
- Posts AI-generated response
- Verifies successful posting
- Applies rate limiting between replies

## 🛡️ Safety Features

### **Dry-Run Mode**
- Test without posting actual replies
- Validate all components work correctly
- Safe for initial testing and debugging

### **Rate Limiting**
- Built-in delays between replies
- Prevents LinkedIn rate limiting
- Respects platform guidelines

### **Error Handling**
- Comprehensive error catching and logging
- Graceful failure handling
- Detailed error messages for debugging

### **Session Validation**
- Automatic session verification
- Expired session detection
- Clear guidance for session renewal

## 📝 Usage Examples

### Basic Usage

```bash
# Run with default settings
python main.py

# Test without posting (recommended first)
python main.py --dry-run
```

### Filtered Responses

```bash
# Only respond to mentions containing specific keywords
python main.py --keywords python automation ai

# Limit replies per run
python main.py --max-replies 5
```

### Background Operation

```bash
# Run browser in background
export BROWSER_HEADLESS=true
python main.py
```

## 🔍 Monitoring and Debugging

### Log Files

- **`linkedin_auto_responder.log`**: Detailed execution logs
- **Console output**: Real-time status updates
- **Session verification**: Automatic session health checks

### Common Issues

| Issue | Solution |
|-------|----------|
| Session expired | Run `python save_session.py` again |
| API key invalid | Check `.env` file and OpenRouter account |
| Browser issues | Update Chrome and ChromeDriver |
| Rate limiting | Reduce `MAX_REPLIES` or increase delays |

### Testing

```bash
# Run comprehensive system tests
python test_setup.py

# Verify session validity
python save_session.py
# Choose option 2: Verify existing session
```

## 📈 Performance and Limits

### **Rate Limits**
- **Replies per run**: Configurable (default: 10)
- **Delay between replies**: 5 seconds minimum
- **Notifications checked**: Configurable (default: 50)

### **API Usage**
- **OpenRouter calls**: 1 per reply generated
- **Cost**: Minimal (OpenRouter has free tiers)
- **Response time**: 2-5 seconds per reply

### **Browser Resources**
- **Memory**: ~100-200MB per browser instance
- **CPU**: Low during idle, moderate during processing
- **Network**: LinkedIn + OpenRouter API calls

## 🤝 Contributing

### Development Setup

```bash
# Install development dependencies
pip install -r requirements.txt

# Run tests
python test_setup.py

# Check code quality
python -m flake8 *.py
```

### Code Structure

- **Modular design**: Each component is independent
- **Error handling**: Comprehensive try-catch blocks
- **Logging**: Structured logging throughout
- **Configuration**: Environment-based settings

## 📄 License

This project is for educational and personal use. Please respect LinkedIn's Terms of Service and use responsibly.

## ⚠️ Important Notes

### **LinkedIn Compliance**
- Respect LinkedIn's Terms of Service
- Use responsibly and don't spam
- Monitor logs to ensure proper operation
- Start with dry-run mode to test

### **Security**
- Never commit `.env` or `linkedin_state.json` to version control
- Keep your API key secure
- Use proper file permissions (600 for sensitive files)

### **Best Practices**
- Start with dry-run mode
- Monitor logs regularly
- Test with small reply limits first
- Keep sessions updated

## 🆘 Support

### Troubleshooting

1. **Run system tests**: `python test_setup.py`
2. **Check logs**: `tail -f linkedin_auto_responder.log`
3. **Verify session**: `python save_session.py` (option 2)
4. **Check configuration**: Verify `.env` file contents

### Common Commands

```bash
# Test setup
python test_setup.py

# Verify session
python save_session.py

# Dry run test
python main.py --dry-run

# Go live
python main.py
```

---

**🎉 Your LinkedIn Auto Responder is ready to automate your professional networking!**

*Built with ❤️ using Python, Selenium, and DeepSeek AI*
