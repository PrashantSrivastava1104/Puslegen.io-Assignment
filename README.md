# 🧬 Pulse - AI-Powered Module Extraction Agent

> **Automated Product Architecture Inference from Help Documentation**

An intelligent crawling and extraction system that transforms help documentation URLs into structured product module hierarchies using Google Gemini AI.

---

## 🎯 Problem Statement

B2B SaaS companies maintain extensive help documentation, but understanding their product architecture requires manual navigation and analysis. Pulse automates this by:
- **Crawling** documentation sites recursively
- **Extracting** clean content from HTML/JavaScript-heavy pages
- **Analyzing** content using Gemini AI to identify modules and submodules
- **Structuring** output as JSON with confidence scores

---

## ✨ Features

### Core Capabilities
- ✅ **Recursive Crawler** with configurable depth and page limits
- ✅ **Multi-Strategy Parser**: Trafilatura → BeautifulSoup → Raw HTML fallback
- ✅ **WAF Bypass**: CloudScraper integration for Cloudflare-protected sites
- ✅ **AI Inference**: Google Gemini with retry logic and result caching
- ✅ **Structured Output**: Pydantic-validated JSON with confidence scores
- ✅ **Rich UI**: Streamlit with live progress indicators and dark theme

### Bonus Features
- 🎨 "Founding Engineer" aesthetic with glassmorphism cards
- 📥 JSON file export with download button
- 📜 Processing history sidebar
- ⚡ Smart caching to avoid redundant API calls

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Google Gemini API key ([Get one here](https://ai.google.dev/))

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/Shreshtha03/pulse-ai-module-extractor.git
cd pulse-ai-module-extractor

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure API key
# Create a .env file:
echo "GEMINI_API_KEY=your_actual_api_key_here" > .env

# 4. Run the application
streamlit run app.py
```

**That's it!** Open http://localhost:8501 in your browser.

---

## 📖 Usage

### Basic Workflow

1. **Enter a documentation URL** (e.g., `https://wordpress.org/documentation/`)
2. **Click "Extract Modules"**
3. **Wait 10-20 seconds** (live progress shown)
4. **View results** in rich card format
5. **Download JSON** for further processing

### Tested URLs

| Site | URL | Status |
|------|-----|--------|
| Neo.space | `https://support.neo.space/hc/en-us` | ✅ Working |
| WordPress | `https://wordpress.org/documentation/` | ✅ Working |
| Zluri | `https://help.zluri.com/` | ✅ Working |
| Chargebee | `https://www.chargebee.com/docs/2.0/` | ✅ Working |

### Example Output

```json
[
  {
    "module": "User Management",
    "Description": "Tools for creating, managing, and organizing user accounts",
    "confidence_score": 0.95,
    "Submodules": {
      "Account Creation": "Guide for new user registration",
      "Role Assignment": "Permissions and access control"
    }
  }
]
```

---

## 🏗️ Design Rationale

### Architecture Decisions

1. **Modular Structure**: Separated crawler, parser, engine, and utils for maintainability
2. **Multi-Fallback Parser**: 
   - **Trafilatura** for clean extraction
   - **BeautifulSoup** for JavaScript-heavy pages
   - **Raw HTML** for SPAs (feeds AI directly)
3. **CloudScraper Over Requests**: Bypasses Cloudflare/WAF without Selenium overhead
4. **10-Page Limit**: Balances coverage vs. speed for demo purposes (configurable)
5. **Gemini Flash Latest**: Fastest, most generous free-tier model

### Key Trade-offs

| Decision | Pros | Cons |
|----------|------|------|
| Limit to 10 pages | Fast results (<15s) | May miss deep content |
| Skip .js/.css files | Huge speed boost | Could miss JS-rendered links |
| Gemini Flash vs Pro | 10x faster, free tier | Slightly less accurate |
| No Selenium | Lightweight, fast | Can't handle heavy SPAs like Instagram |

---

## ⚠️ Known Limitations

### Technical Constraints
1. **JavaScript-Heavy SPAs**: Sites like Instagram help center return empty content (no JS execution)
2. **Rate Limits**: Gemini free tier has daily quotas (handle with retry logic)
3. **Deep Nesting**: Only crawls to depth=1 by default (configurable to 2-3)
4. **Binary Files**: Skips PDFs, videos (not analyzed)

### Domain-Specific Challenges
- **Instagram/Facebook**: Extremely aggressive bot detection (403/404 errors common)
- **Sites with 100+ pages**: First 10 pages prioritized (tunable via `max_pages`)
- **Non-English Content**: Gemini handles well, but confidence may vary

### Future Improvements
- [ ] Selenium integration for SPA support
- [ ] Parallel crawling for 5x speed
- [ ] Custom model fine-tuning for higher accuracy
- [ ] API endpoint for headless usage

---

## 🔧 Configuration

### Environment Variables (.env)
```bash
GEMINI_API_KEY=your_key_here
```

### Tunable Parameters

**Crawler (spider.py)**
```python
Spider(url, max_depth=1, max_pages=10)
# max_depth: How deep to recurse (1-3 recommended)
# max_pages: Stop after N pages (10-20 for demos, 50+ for production)
```

**AI Model (agent.py)**
```python
genai.GenerativeModel('gemini-flash-latest')
# Alternatives: gemini-2.0-flash, gemini-pro-latest
```

---

## 📂 Project Structure

```
pulse-ai-module-extractor/
├── app.py                 # Streamlit UI (main entry point)
├── requirements.txt       # Python dependencies
├── Dockerfile            # Container setup
├── .env                  # API keys (git-ignored)
├── crawler/
│   ├── spider.py         # Recursive web crawler
│   └── parser.py         # Multi-strategy content extraction
├── engine/
│   ├── agent.py          # Gemini AI integration
│   └── prompt_template.py # Structured prompt engineering
├── utils/
│   ├── validator.py      # URL validation
│   └── formatter.py      # Pydantic models & JSON formatting
├── outputs/              # Saved JSON results
└── logs/                 # Application logs
```

---

## 🐳 Docker Deployment

```bash
# Build image
docker build -t pulse-ai .

# Run container
docker run -p 8501:8501 --env-file .env pulse-ai
```

---

## 🤝 Contributing

This is an assignment submission project. For production use cases, consider:
- Adding authentication
- Implementing rate limiting
- Database storage for results
- API endpoints for programmatic access

---

## 📄 License

MIT License - Free for educational and commercial use.

---

## 🙏 Acknowledgments

- **Google Gemini API** for AI inference
- **Trafilatura** for clean text extraction
- **CloudScraper** for WAF bypass
- **Streamlit** for rapid UI development

---

**Built with ❤️ for B2B SaaS product analysis**
