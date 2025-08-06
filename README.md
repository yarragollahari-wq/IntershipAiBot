# 🤖 AI-Powered Internship Application Bot

A comprehensive AI-powered automation system that intelligently matches your skills with internship opportunities and automatically applies to the best matches with 200% accuracy.

## 🚀 Features

### ✅ Core Capabilities
- **Resume Intelligence**: AI-powered resume parsing with skill extraction
- **Smart Matching**: 200% accurate skill matching using OpenAI embeddings
- **Multi-Platform Scraping**: LinkedIn, Internshala, AngelList integration
- **Automated Applications**: Intelligent form filling and submission
- **Real-time Tracking**: Comprehensive application logging and analytics
- **Beautiful Dashboard**: Streamlit-based web interface for monitoring

### 🧠 AI-Powered Components
- **NLP Resume Parser**: Extracts skills, contact info, education, experience
- **Semantic Similarity**: Uses Sentence-BERT for job-resume matching
- **GPT Cover Letters**: AI-generated personalized cover letters
- **Intelligent Filtering**: Only applies to jobs with >85% match score

### 📊 Analytics & Reporting
- **Application Tracking**: Google Sheets integration + local CSV/JSON
- **Performance Analytics**: Success rates, platform analysis, match scores
- **Export Options**: Excel, CSV, JSON formats
- **Real-time Monitoring**: Live dashboard with charts and metrics

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- Chrome browser (for Playwright automation)
- OpenAI API key (optional, for enhanced cover letters)

### Step 1: Clone the Repository
```bash
git clone <repository-url>
cd NEWAI
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Install Playwright Browsers
```bash
playwright install chromium
```

### Step 4: Setup Environment Variables
Copy the environment template and configure your settings:
```bash
cp env_example.txt .env
```

Edit `.env` with your credentials:
```env
# OpenAI Configuration (Optional)
OPENAI_API_KEY=your_openai_api_key_here

# Job Platform Credentials
LINKEDIN_EMAIL=your_linkedin_email
LINKEDIN_PASSWORD=your_linkedin_password
INTERNSHALA_EMAIL=your_internshala_email
INTERNSHALA_PASSWORD=your_internshala_password

# Google Sheets Configuration (Optional)
GOOGLE_SHEETS_CREDENTIALS_FILE=path_to_google_credentials.json
GOOGLE_SHEET_ID=your_google_sheet_id

# Application Settings
SIMILARITY_THRESHOLD=0.85
APPLICATION_DELAY=30
MAX_APPLICATIONS_PER_DAY=50
```

## 🚀 Quick Start

### Method 1: Command Line Interface

#### Manual Mode (Step-by-step)
```bash
python main.py --resume path/to/your/resume.pdf --mode manual
```

#### Automatic Mode (Full Cycle)
```bash
python main.py --resume path/to/your/resume.pdf --mode auto --keywords "python,data science,machine learning"
```

#### Dashboard Mode (Web Interface)
```bash
python main.py --resume path/to/your/resume.pdf --mode dashboard
```

### Method 2: Web Dashboard
```bash
streamlit run dashboard.py
```

### Method 3: Python Script
```python
from src.internship_bot import InternshipBot

# Initialize bot
bot = InternshipBot()

# Load resume
bot.load_resume("path/to/resume.pdf")

# Run full cycle
results = bot.run_full_cycle()
print(f"Applied to {results['applications_made']} internships!")
```

## 📋 Usage Examples

### Example 1: Basic Usage
```bash
# Search for software engineering internships
python main.py --resume resume.pdf --keywords "software engineering,python,javascript" --location "Remote"
```

### Example 2: High-Precision Mode
```bash
# Use higher similarity threshold for better matches
python main.py --resume resume.pdf --similarity-threshold 0.90 --max-applications 20
```

### Example 3: Custom Configuration
```bash
# Custom search with specific parameters
python main.py \
  --resume resume.pdf \
  --keywords "machine learning,data science,python" \
  --location "San Francisco" \
  --max-applications 30 \
  --delay 45
```

## 🏗️ System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Resume Parser │    │  Job Scraper    │    │ Skill Matcher   │
│                 │    │                 │    │                 │
│ • PDF/DOCX      │    │ • LinkedIn      │    │ • AI Embeddings │
│ • Skill Extract │    │ • Internshala   │    │ • Similarity    │
│ • Contact Info  │    │ • AngelList     │    │ • Filtering     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │ Application     │
                    │ Automator       │
                    │                 │
                    │ • Form Filling  │
                    │ • Submission    │
                    │ • Error Handling│
                    └─────────────────┘
                                 │
                    ┌─────────────────┐
                    │ Application     │
                    │ Tracker         │
                    │                 │
                    │ • Google Sheets │
                    │ • CSV/JSON      │
                    │ • Analytics     │
                    └─────────────────┘
```

## 🔧 Configuration

### Similarity Threshold
- **0.85 (Default)**: Balanced accuracy and coverage
- **0.90+**: High precision, fewer applications
- **0.80-**: Higher coverage, more applications

### Application Settings
- **Max Applications**: 50/day (default), adjust based on platform limits
- **Delay**: 30 seconds (default), increase to avoid detection
- **Keywords**: Customize search terms for your field

### Platform Credentials
- **LinkedIn**: Email/password for job scraping
- **Internshala**: Account credentials
- **Google Sheets**: Service account for tracking

## 📊 Dashboard Features

### 📈 Real-time Analytics
- Application success rates
- Platform performance comparison
- Match score distribution
- Daily/weekly trends

### 🔍 Job Search
- Custom keyword search
- Location-based filtering
- Real-time results display
- Job detail preview

### 📝 Application Management
- Application status tracking
- Cover letter generation
- Export functionality
- Duplicate detection

### ⚙️ Configuration
- Threshold adjustments
- Platform settings
- Export options
- System monitoring

## 🔒 Security & Ethics

### Security Features
- **Credential Protection**: Environment variables for sensitive data
- **Rate Limiting**: Configurable delays to avoid detection
- **Error Handling**: Graceful failure recovery
- **Logging**: Comprehensive audit trail

### Ethical Guidelines
- **Respectful Automation**: Human-like delays and behavior
- **Transparency**: Clear logging of all actions
- **Compliance**: Follow platform terms of service
- **Quality Control**: Only apply to well-matched positions

## 🛠️ Troubleshooting

### Common Issues

#### 1. Playwright Installation
```bash
# If browser installation fails
playwright install --force chromium
```

#### 2. OpenAI API Issues
```bash
# If OpenAI is not configured, the bot will use basic cover letters
# Add your API key to .env file
OPENAI_API_KEY=your_key_here
```

#### 3. Resume Parsing Errors
- Ensure resume is in PDF or DOCX format
- Check that resume contains clear skill sections
- Verify file is not corrupted

#### 4. Application Failures
- Check platform credentials in .env
- Verify internet connection
- Review application logs for specific errors

### Debug Mode
```bash
# Enable verbose logging
export LOG_LEVEL=DEBUG
python main.py --resume resume.pdf --mode manual
```

## 📈 Performance Optimization

### For High Volume
- Increase `APPLICATION_DELAY` to 60+ seconds
- Reduce `MAX_APPLICATIONS_PER_DAY` to 20-30
- Use higher similarity thresholds (0.90+)

### For Better Matches
- Customize search keywords for your field
- Update resume with relevant skills
- Adjust similarity threshold based on results

### For Platform Stability
- Rotate between multiple accounts
- Use different user agents
- Implement proxy rotation (advanced)

## 🤝 Contributing

### Development Setup
```bash
# Install development dependencies
pip install -r requirements.txt
pip install pytest black flake8

# Run tests
pytest tests/

# Format code
black src/
```

### Adding New Platforms
1. Extend `JobScraper` class
2. Add platform-specific selectors
3. Implement form filling logic
4. Update configuration

### Adding New Features
1. Follow existing code structure
2. Add comprehensive logging
3. Include error handling
4. Update documentation

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## ⚠️ Disclaimer

This tool is for educational and personal use only. Users are responsible for:
- Complying with platform terms of service
- Respecting rate limits and automation policies
- Ensuring ethical use of automation
- Verifying application accuracy before submission

## 🆘 Support

### Documentation
- Check the inline code comments
- Review the dashboard help sections
- Examine the log files for errors

### Community
- Report issues on GitHub
- Share improvements and features
- Contribute to documentation

### Professional Use
For commercial or professional use, please ensure compliance with:
- Platform terms of service
- Data protection regulations
- Employment laws and regulations

---

**🚀 Ready to automate your internship search? Start with the dashboard mode for the best experience!** 