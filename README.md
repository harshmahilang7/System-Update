# System Update Auto-Blogging System

India's daily tech update blog automation system for `systemupdate.in`.

## Quick Start

### 1. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 2. Configure WordPress
Copy `.env.example` to `.env` and add your credentials:

```env
WP_URL=https://systemupdate.in
WP_USERNAME=your_username
WP_APP_PASSWORD=xxxx_xxxx_xxxx_xxxx_xxxx_xxxx_xxxx_xxxx
```

**Generate WordPress App Password:**
1. Go to WordPress Admin > Users > Profile
2. Scroll to Application Passwords
3. Create new password with a name like "AutoBlog"
4. Copy the generated password to `.env`

### 3. Run the System
```powershell
python main.py
```

## Features

- **AI-Powered Article Generation** - Creates SEO-optimized, human-like articles
- **Real-time SEO Audit** - Checks keyword density, readability, E-E-A-T score
- **WordPress Auto-Publish** - Direct API publishing with categories & tags
- **Local Backup** - Saves all articles as markdown files

## Project Structure

```
├── main.py              # Main CLI interface
├── article_generator.py # AI article generation
├── wordpress_publisher.py # WordPress REST API integration
├── seo_audit.py         # SEO analysis & scoring
├── config.json          # Configuration settings
├── requirements.txt     # Python dependencies
└── articles/            # Generated articles folder
```

## Usage

1. Run `python main.py`
2. Enter topic, category, keywords
3. Preview article + SEO scores
4. Choose: Publish / Save / Regenerate

## SEO Scores Explained

| Score | Rating |
|-------|--------|
| 90-100 | Excellent |
| 80-89 | Good |
| 70-79 | Needs Work |
| <70 | Needs Revision |

## Adding AI Enhancement (Optional)

For more natural articles, add OpenAI API key to `.env`:
```env
OPENAI_API_KEY=sk-your-key
```

The system will use AI for article generation while maintaining SEO optimization.

---

*Author: Harsh Mahilang | System Update India*