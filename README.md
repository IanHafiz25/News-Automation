# 🌍 Global News Automation System

A comprehensive news automation system that fetches, translates, and summarizes news from around the world. Features automatic translation of non-English articles, enhanced AI-powered summaries, and email delivery system.

## ✨ Features

### 🌐 Global News Coverage
- **50+ News Sources** from around the world
- **Multi-language Support** with automatic translation
- **Regional Coverage**: Europe, Asia, Americas, Middle East, Africa
- **Categories**: General, Technology, Business, Health & Science, Sports, Entertainment

### 🔄 Smart Processing
- **Automatic Language Detection** using advanced NLP
- **Google Translate Integration** for seamless translation
- **Enhanced AI Summaries** with key points, people, locations, and impact assessment
- **Real-time Processing** with async operations

### 📧 Email Automation
- **Daily News Summaries** with beautiful HTML formatting
- **Category-specific Emails** for targeted news delivery
- **Gmail Integration** with secure app password authentication
- **Translation Indicators** showing original language

### 🖥️ Web Interface
- **Modern Dashboard** with real-time news updates
- **Smart Category Filtering** with article counts
- **Responsive Design** for all devices
- **Email Settings Panel** for easy configuration

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Gmail account with App Password (for email features)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/news-automation.git
   cd news-automation
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   
   # Windows
   .venv\Scripts\activate
   
   # macOS/Linux
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure email settings** (optional)
   ```bash
   # Copy the example configuration
   cp email_config.env.example email_config.env
   
   # Edit with your Gmail credentials
   nano email_config.env
   ```

5. **Run the application**
   ```bash
   python -c "
   import sys
   sys.path.append('.')
   from web_ui.app import app
   import uvicorn
   uvicorn.run(app, host='localhost', port=8001)
   "
   ```

6. **Access the web interface**
   - Open your browser to: http://localhost:8001
   - Email settings: http://localhost:8001/email-settings

## 📁 Project Structure

```
news-automation/
├── src/                          # Core source code
│   ├── news_scraper.py          # News scraping engine
│   ├── translation_service.py   # Translation and language detection
│   ├── summary_service.py       # Enhanced summary generation
│   └── global_news_sources.py   # Global news sources configuration
├── mcp_server/                   # Model Context Protocol server
│   ├── main.py                  # Main MCP server
│   └── email_mcp.py             # Email automation server
├── web_ui/                       # Web interface
│   ├── app.py                   # FastAPI web application
│   └── templates/               # HTML templates
├── scripts/                      # Utility scripts
│   └── daily_email_scheduler.py # Email scheduling
├── requirements.txt              # Python dependencies
├── .gitignore                   # Git ignore rules
└── README.md                    # This file
```

## 🌍 Global News Sources

The system includes news sources from:

### English Sources
- BBC News, CNN, Reuters, Guardian, Al Jazeera
- Associated Press, The Guardian, Financial Times
- TechCrunch, Ars Technica, MIT Technology Review

### European Sources (Auto-translated)
- **French**: Le Monde
- **German**: Der Spiegel
- **Spanish**: El País
- **Italian**: La Repubblica
- **Dutch**: De Volkskrant
- **Swedish**: Aftonbladet, Dagens Nyheter
- **Norwegian**: VG
- **Danish**: Politiken
- **Finnish**: Helsingin Sanomat

### Asian Sources
- **China**: Xinhua News, People's Daily
- **Japan**: NHK World, The Japan Times
- **South Korea**: Yonhap News, The Korea Herald
- **Malaysia**: The Star Malaysia, New Straits Times
- **Singapore**: The Straits Times

### Americas
- **Brazil**: Globo (Portuguese)
- **Argentina**: Clarín (Spanish)
- **Mexico**: El Universal (Spanish)
- **Canada**: The Globe and Mail

## 🔧 Configuration

### Email Setup

1. **Enable 2-Factor Authentication** on your Gmail account
2. **Generate App Password**:
   - Go to Google Account settings
   - Security → 2-Step Verification → App passwords
   - Generate password for "Mail"
3. **Configure environment variables**:
   ```bash
   GMAIL_EMAIL=your-email@gmail.com
   GMAIL_APP_PASSWORD=your-16-character-app-password
   RECIPIENT_EMAIL=recipient@example.com
   ```

### Customizing News Sources

Edit `src/global_news_sources.py` to add or modify news sources:

```python
{
    "name": "Your News Source",
    "url": "https://example.com/rss.xml",
    "type": "rss",
    "language": "en",
    "region": "Your Region",
    "category": "General",
    "enabled": True
}
```

## 📧 Email Features

### Daily Summaries
- Automatic daily news compilation
- Beautiful HTML formatting
- Translation indicators
- Category organization

### Category Emails
- Send specific category news
- Smart category dropdown
- Article count indicators
- Enhanced summaries

### Test Emails
- Test email functionality
- Credential validation
- Real-time feedback

## 🛠️ Development

### Adding New Features

1. **New News Sources**: Add to `src/global_news_sources.py`
2. **Translation Languages**: Extend `src/translation_service.py`
3. **Summary Enhancements**: Modify `src/summary_service.py`
4. **Web Interface**: Update `web_ui/templates/`

### Running Tests

```bash
# Test email functionality
python test_email_system.py

# Test Gmail credentials
python test_gmail_credentials.py
```

## 📊 System Statistics

- **Total Sources**: 50+ global news sources
- **Languages**: 15+ languages with auto-translation
- **Regions**: 6 continents covered
- **Categories**: 10+ news categories
- **Processing**: Async operations for optimal performance

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Google Translate API** for translation services
- **Beautiful Soup** for web scraping
- **FastAPI** for the web interface
- **All news sources** for providing RSS feeds

## 📞 Support

If you encounter any issues:

1. Check the [troubleshooting guide](EMAIL_TROUBLESHOOTING.md)
2. Review the [Gmail setup guide](GMAIL_SETUP_GUIDE.md)
3. Open an issue on GitHub

---

**Made with ❤️ for global news accessibility**