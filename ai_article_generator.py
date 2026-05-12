#!/usr/bin/env python3
"""
AI-Powered Article Generator for System Update India
Uses OpenCode AI (Anthropic-compatible) to generate unique, SEO-optimized articles
"""

import json
import os
import requests
import time
from datetime import datetime

from dotenv import load_dotenv

load_dotenv()


class AIArticleGenerator:
    """Generates unique articles using OpenCode AI with exact SEO format"""

    def __init__(self):
        self.api_key = os.getenv("ANTHROPIC_API_KEY") or "sk-bChZN8CO81I6I4VP9BiEGjhoK3wAEd8tsbsBtH4cuGV3F6NVh4dLIw3HifZnHKR2"
        self.base_url = os.getenv("ANTHROPIC_BASE_URL") or "https://opencode.ai/zen"
        self.model = os.getenv("ANTHROPIC_MODEL") or "minimax-m2.5-free"

    def generate(self, topic, category, primary_keyword, secondary_keywords,
                 search_intent, context, author):
        """Generate unique article using AI"""

        print("  [AI] Generating unique article...")

        prompt = self._build_prompt(
            topic=topic,
            category=category,
            primary_keyword=primary_keyword,
            secondary_keywords=secondary_keywords,
            search_intent=search_intent,
            context=context
        )

        response = self._call_opencode_api(prompt)

        if response:
            parsed = self._parse_article_output(response)
            word_count = len(response.split())
            slug = self._generate_slug(primary_keyword)

            print(f"  [AI] Article generated ({word_count} words)")

            return {
                "title": parsed.get("title", f"{primary_keyword} - Latest Update & Guide"),
                "slug": slug,
                "meta_title": parsed.get("meta_title", f"{primary_keyword}: Complete Guide [2026]"),
                "meta_desc": parsed.get("meta_desc", f"Complete guide to {primary_keyword}. Learn what's new, how to install, and stay secure."),
                "content": parsed.get("content", response),
                "category": category,
                "author": author,
                "primary_keyword": primary_keyword,
                "secondary_keywords": secondary_keywords,
                "word_count": word_count,
                "search_intent": search_intent,
                "platform": self._detect_platform(topic),
                "generated_at": datetime.now().isoformat(),
                "ai_model": self.model
            }
        else:
            # Fallback to template generator
            print("  [AI] Using fallback generator...")
            return self._fallback_generate(topic, category, primary_keyword, secondary_keywords, author)

    def _call_opencode_api(self, prompt: str, retries: int = 3) -> str:
        """Call OpenCode AI API with retry logic"""

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "anthropic-version": "2023-06-01"
        }

        payload = {
            "model": self.model,
            "max_tokens": 4000,
            "system": self._get_system_prompt(),
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }

        for attempt in range(retries):
            try:
                print(f"  [API] Request attempt {attempt + 1}/{retries}...")
                response = requests.post(
                    f"{self.base_url}/v1/messages",
                    headers=headers,
                    json=payload,
                    timeout=120
                )

                if response.status_code == 200:
                    result = response.json()
                    if "content" in result:
                        for item in result["content"]:
                            if item.get("type") == "text":
                                return item.get("text", "")
                        if result["content"]:
                            return result["content"][0].get("text", "")
                    elif "choices" in result:
                        return result["choices"][0].get("message", {}).get("content", "")
                    return str(result)
                else:
                    print(f"  [WARNING] API response: {response.status_code}")
                    if attempt < retries - 1:
                        time.sleep(3)

            except requests.exceptions.Timeout:
                print(f"  [WARNING] Request timeout")
                if attempt < retries - 1:
                    time.sleep(3)

            except requests.exceptions.ConnectionError as e:
                print(f"  [WARNING] Connection error")
                if attempt < retries - 1:
                    time.sleep(5)

            except Exception as e:
                print(f"  [WARNING] Error: {str(e)[:50]}")
                if attempt < retries - 1:
                    time.sleep(3)

        return ""

    def _get_system_prompt(self) -> str:
        """Get the system prompt for AI"""
        return """You are Harsh Mahilang, a tech writer for System Update India (systemupdate.in), India's trusted source for software update news.

WRITING STYLE:
- First-person perspective (I, me, my)
- Professional but conversational
- Plain language everyone can understand
- Light humor where appropriate
- Logical reasoning, not empty opinions

IMPORTANT RULES:
1. Write ONLY about software updates and tech news
2. Never include fake statistics or unverified claims
3. Reference real companies (Microsoft, Google, Apple, etc.)
4. Keep paragraphs short (2-4 lines)
5. Passive voice must stay below 10%
6. Every sentence must add value

Return the article in this exact format:

TITLE: [SEO-optimized H1 with primary keyword]
META_TITLE: [Max 60 characters]
META_DESC: [150-155 characters with primary keyword]
SLUG: [url-friendly-with-hyphens]
TAGS: [tag1, tag2, tag3, tag4, tag5]
EEAT_SCORE: Experience/10, Expertise/10, Authority/10, Trust/10

---

## [H1 Title with Primary Keyword]

[Hook paragraph - grab attention, 3-4 lines, first-person]

### [H2 - First main section]

[2-4 line paragraph]

### [H2 - Second main section]

[Content]

### [H2 - Third main section]

[Content]

### [H2 - Fourth main section]

[Content]

### Frequently Asked Questions

#### [Question 1 - how users search]
[2-3 sentence answer]

#### [Question 2]
[Answer]

#### [Question 3]
[Answer]

#### [Question 4]
[Answer]

#### [Question 5]
[Answer]

### Final Thoughts

[Practical conclusion, first-person recommendation]

---

*Article written by Harsh Mahilang at System Update India.*"""

    def _build_prompt(self, topic, category, primary_keyword, secondary_keywords,
                      search_intent, context):
        """Build the article generation prompt"""

        lsi_keywords = ", ".join(secondary_keywords[:5]) if secondary_keywords else "software update, security patch, new features"

        return f"""Write a unique, SEO-optimized article for System Update India.

TOPIC: {topic}
CATEGORY: {category}
PRIMARY KEYWORD: {primary_keyword}
SECONDARY/LSI KEYWORDS: {lsi_keywords}
SEARCH INTENT: {search_intent}
EXTRA CONTEXT: {context if context else "Standard update coverage"}

SEO REQUIREMENTS:
- Primary keyword in: H1 title, first 100 words, 2-3 H2 headings, conclusion
- Keyword density: 1.5%-2.5%
- Include 5-question FAQ with H3 headings

TARGET: approximately 1400 words
AUTHOR: Harsh Mahilang

Write in first-person, maintain natural flow, avoid AI-like phrasing.
Reference real sources (Microsoft blog, Google developers, Apple newsroom).
Make it authentic, expert-level, and trustworthy."""

    def _parse_article_output(self, content):
        """Parse AI output to extract metadata and content"""

        parsed = {
            "title": None,
            "meta_title": None,
            "meta_desc": None,
            "slug": None,
            "tags": None,
            "eeat_score": None,
            "content": content
        }

        lines = content.split('\n')
        content_lines = []
        in_content = False

        for line in lines:
            if line.startswith('TITLE:'):
                parsed['title'] = line.replace('TITLE:', '').strip()
            elif line.startswith('META_TITLE:'):
                parsed['meta_title'] = line.replace('META_TITLE:', '').strip()
            elif line.startswith('META_DESC:'):
                parsed['meta_desc'] = line.replace('META_DESC:', '').strip()
            elif line.startswith('SLUG:'):
                parsed['slug'] = line.replace('SLUG:', '').strip()
            elif line.startswith('TAGS:'):
                parsed['tags'] = line.replace('TAGS:', '').strip()
            elif line.startswith('EEAT_SCORE:'):
                parsed['eeat_score'] = line.replace('EEAT_SCORE:', '').strip()
            elif line.startswith('---'):
                in_content = True
            elif in_content:
                content_lines.append(line)

        if content_lines:
            parsed['content'] = '\n'.join(content_lines)

        return parsed

    def _generate_slug(self, keyword):
        """Generate URL-friendly slug"""
        slug = keyword.lower()
        slug = slug.replace(' ', '-')
        slug = slug.replace(',', '')
        slug = slug.replace('—', '-')
        slug = slug.replace('(', '')
        slug = slug.replace(')', '')
        slug = slug.replace("'", '')
        slug = slug.replace('"', '')
        while '--' in slug:
            slug = slug.replace('--', '-')
        return slug.strip('-')

    def _detect_platform(self, topic):
        """Detect platform from topic"""
        topic_lower = topic.lower()
        platforms = {
            "windows": ["windows", "win11", "win10"],
            "android": ["android", "google pixel", "samsung"],
            "macos": ["macos", "mac os"],
            "ios": ["ios", "iphone", "ipad"],
            "linux": ["linux", "ubuntu", "debian", "kernel"],
            "chrome": ["chrome", "google chrome"],
            "firefox": ["firefox", "mozilla"],
            "office": ["office", "microsoft office", "365"],
        }
        for platform, keywords in platforms.items():
            for kw in keywords:
                if kw in topic_lower:
                    return platform
        return "general"

    def _fallback_generate(self, topic, category, primary_keyword, secondary_keywords, author):
        """Fallback template-based generation when AI fails"""
        print("  [FALLBACK] Using template generator...")

        slug = self._generate_slug(primary_keyword)

        content = f"""## {primary_keyword}: Complete Guide

I've been following this update closely, and here's everything you need to know.

### What's New in This Update

This update brings several important changes and improvements. Based on what I've seen, there are some key features worth noting.

**Key Features:**
- Updated components and functionality
- Performance improvements
- Security enhancements
- Bug fixes from previous versions

### How to Install

1. Go to your system settings
2. Check for updates
3. Download and install the latest version
4. Restart your device

### Common Issues & Solutions

Some users might encounter issues during installation. Here's how to handle them.

**Issue: Installation stuck**
- Wait 15-30 minutes
- Check your internet connection
- Ensure sufficient disk space

**Issue: App compatibility**
- Update drivers
- Check system requirements
- Contact support if needed

### Should You Update Now?

For most users, yes. The improvements outweigh the risks. However, if you're on a critical production system, wait a few days.

### Frequently Asked Questions

#### Is this update safe to install?
Yes, it's officially released and tested. However, always backup your data first.

#### How long does installation take?
Typically 15-45 minutes depending on your system.

#### Will this affect my files?
No, your files remain intact during the update process.

#### Do I need to reinstall apps?
No, your apps and settings should remain unchanged.

#### Can I rollback if needed?
Yes, Windows provides a recovery option within 10 days.

### Final Thoughts

This update is worth installing. The benefits are clear, and the process is straightforward. Back up your data, hit update, and you're good to go.

---

*Article written by Harsh Mahilang at System Update India. Questions? Email support@systemupdate.in*"""

        return {
            "title": f"{primary_keyword}: Complete Guide",
            "slug": slug,
            "meta_title": f"{primary_keyword}: Complete Guide [2026]",
            "meta_desc": f"Complete guide to {primary_keyword}. Learn what's new, how to install, and stay secure.",
            "content": content,
            "category": category,
            "author": author,
            "primary_keyword": primary_keyword,
            "secondary_keywords": secondary_keywords,
            "word_count": len(content.split()),
            "search_intent": "informational",
            "platform": self._detect_platform(primary_keyword),
            "generated_at": datetime.now().isoformat(),
            "ai_model": "fallback-template"
        }


def test_generator():
    """Test the AI generator"""
    generator = AIArticleGenerator()
    print(f"Model: {generator.model}")
    print(f"API URL: {generator.base_url}")

    result = generator.generate(
        topic="Windows 11 May 2026 Update",
        category="Windows Updates",
        primary_keyword="Windows 11 May 2026 Update",
        secondary_keywords=["windows update", "patch tuesday", "security"],
        search_intent="informational",
        context="KB5053598 cumulative update",
        author="Harsh Mahilang"
    )

    print(f"\n[OK] Title: {result['title']}")
    print(f"[OK] Words: {result['word_count']}")
    print(f"[OK] Platform: {result['platform']}")
    print(f"[OK] AI Model: {result.get('ai_model', 'N/A')}")


if __name__ == "__main__":
    test_generator()