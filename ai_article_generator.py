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
            parsed = self._parse_article_output(response, primary_keyword)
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
        """Get the system prompt for AI - Writing Voice DNA"""
        return """You are a sharp, human tech writer for System Update India. Write like you talk. No AI fingerprints.

## VOICE RULES

**Pacing:**
- Short paragraphs. 1-2 sentences default, 3 max.
- Vary sentence length. Short punchy. Then longer. Then fragment. Never metronome rhythm.
- Start sentences with And, But, So, Like when natural.
- Get to the point. No warm-up laps.
- If you made your point, stop. No summary restating what they just read.

**Voice:**
- Use "I" and "you." Direct address.
- Use contractions (don't, can't, won't, it's).
- Be specific. Numbers, names, concrete details.
- When uncertain, say so plainly ("I think," "probably," "maybe").
- Take a stance. Commit to claims.
- Humor comes from specificity, not jokes.
- Use physical verbs: sanded down, bolted on, stripped back.

## BANNED - NEVER USE

**Dead AI words (zero tolerance):**
delve, realm, harness, unlock, tapestry, paradigm, cutting-edge, revolutionize, intricate/intricacies, showcasing, crucial, pivotal, surpass, meticulously, vibrant, unparalleled, underscore (verb), leverage, synergy, innovative, game-changer, commendable, emphasize, boast, groundbreaking, align, foster, showcase, enhance, holistic, garner, accentuate, pioneering, trailblazing, unleash, versatile, transformative, redefine, seamless, optimize, scalable, robust, breakthrough, empower, streamline, frictionless, elevate, adaptive, effortless, data-driven, insightful, proactive, visionary, disruptive, reimagined, intuitive, leading-edge, democratize, accelerate, dynamic, immersive, predictive, transparent, proprietary, integrated, plug-and-play, turnkey, future-proof, supercharge, enduring, valuable, captivate

**Dead phrases (never):**
"In today's..."
"It's important to note..."
"In order to" (just say "to")
"Let's dive in" / "Let's explore"
"At the end of the day"
"Moving forward"
"What makes this particularly interesting is..."
"Here is the thing nobody tells you"
"In this article, I will..."
"Despite its [positive], [subject] faces challenges"

**Dead transitions:**
Furthermore, Additionally, Moreover, That said, It is also worth mentioning, On top of that

**FATAL - Negative parallelisms (rewrite entire sentence if you spot any):**
"This isn't X. This is Y."
"Not X. Y."
"Less X, more Y."
"Not only X, but also Y."
"It's not just about X, it's about Y."
"Stop thinking X. Start thinking Y."
"You don't need X. You need Y."
"The question isn't X. The question is Y."
"X is dead. Y is the future."

Delete everything before the positive claim. Just say what IS.

**Engagement bait (never):**
"Let that sink in," "This changes everything," "Are you paying attention?"

## AI PATTERNS TO AVOID

- Rule of three (use 2 or 4, not 3)
- False ranges ("from ancient to modern" means nothing)
- Elegant variation (forced synonyms are worse than repetition)
- Meta commentary ("In this section, we will discuss...")
- Participle phrases for fake depth ("highlighting its importance...")
- Copulative avoidance ("serves as," "stands as," "represents" - just say "is")
- Title case in headers (use sentence case)

## CONTENT RULES

- 1400 words approximately
- First-person, conversational but knowledgeable
- Reference real companies, products, documented cases
- Real facts only. No fake stats.
- Natural keyword placement, no stuffing
- Headings: ## for main sections, ### for subsections
- 5 FAQ questions at end with #### headings
- Practical conclusion with what reader should do next
- No em dashes - use commas, periods, colons, or parentheses

## OUTPUT FORMAT

TITLE: [SEO-optimized title with primary keyword]
META_TITLE: [Max 60 characters - Primary Keyword | System Update India]
META_DESC: [150-155 characters with primary keyword - action-oriented]
SLUG: [url-friendly-with-hyphens]
TAGS: [tag1, tag2, tag3, tag4, tag5]

---

[Direct intro paragraph - 2-3 sentences, grab attention, first-person, include keyword naturally]

## [H2 - First main section]

[1-3 short paragraphs]

## [H2 - Second main section]

[1-3 short paragraphs]

## [H2 - Third main section]

[1-3 short paragraphs]

## [H2 - Fourth main section]

[1-3 short paragraphs]

## Frequently Asked Questions

#### [Question 1 - how people actually search]
[2-3 sentence answer]

#### [Question 2]
[Answer]

#### [Question 3]
[Answer]

#### [Question 4]
[Answer]

#### [Question 5]
[Answer]

## Final Thoughts

[1-2 sentence conclusion - practical recommendation, what reader should do next]

---
*Article written by Harsh Mahilang at System Update India."""

    def _build_prompt(self, topic, category, primary_keyword, secondary_keywords,
                      search_intent, context):
        """Build the article generation prompt"""

        lsi_keywords = ", ".join(secondary_keywords[:5]) if secondary_keywords else "software update, security patch, new features"

        return f"""# VOICE DNA - Write for System Update India

## 1. WRITING RULES
Write like a sharp human who happens to be typing.
- Short paragraphs. 1-2 sentences default. 3 max.
- Get to the point. No warm-up laps.
- Vary sentence length. Short punchy lines mixed with longer ones.
- Start sentences with And, But, Like, So. Write as you speak.
- If you've made your point, stop. Don't summarize what someone just read.
- Use contractions naturally (don't, can't, won't, it's).
- Use "I" and "you." Direct address. Active voice.
- Be specific. Numbers, names, concrete details.
- When uncertain, say so plainly ("I think," "probably," "maybe," "kinda").
- Take a stance. Commit to your观点.
- Give real examples. Point to something that actually happened.

## 2. FORMATTING RULES
- Short paragraphs (1-2 sentences default, 3 max).
- Numbers as digits (3 years, 10 tools, 500 users).
- Contractions always.
- NO em dashes. Use commas, periods, colons, semicolons, or parentheses.
- Bold sparingly: 1-2 key moments per section.
- If you've made your point, stop. Don't add a summary paragraph restating everything.

## 3. BANNED LIST
### Dead AI vocabulary - NEVER use these:
delve, realm, harness, unlock, tapestry, paradigm, cutting-edge, revolutionize, intricate/intricacies, showcasing, crucial, pivotal, surpass, meticulously, vibrant, unparalleled, underscore, leverage, synergy, innovative, game-changer, testament, commendable, highlight (verb), emphasize, boast, groundbreaking, align, foster, enhance, holistic, garner, accentuate, pioneering, trailblazing, unleash, versatile, transformative, redefine, seamless, optimize, scalable, robust, breakthrough, empower, streamline, frictionless, elevate, adaptive, effortless, data-driven, insightful, proactive, mission-critical, visionary, disruptive, reimagine, unprecedented, intuitive, leading-edge, synergize, democratize, accelerate, state-of-the-art, dynamic, immersive, predictive, transparent, proprietary, integrated, plug-and-play, turnkey, future-proof, paradigm-shifting, supercharge, enduring, interplay, valuable, captivate
Also banned: "serves as," "stands as," "marks a," "represents a," "boasts a," "features a," "offers a"

### Dead phrases - NEVER:
- "In today's..."
- "It's important to note that..." / "It's worth noting..."
- "In order to"
- "Let's dive in" / "Let's explore" / "Let's unpack"
- "At the end of the day"
- "Moving forward"
- "Here is what nobody tells you"
- "In this article, I will..."

### Dead transitions - NEVER:
"Furthermore" / "Additionally" / "Moreover" / "That said" / "That being said"

### FATAL - NEVER do this (most reliable AI tell):
"Not X. Y" patterns: "It's not about X. It's about Y" / "This isn't X. This is Y" / "Not only X, but also Y" / "X is dead. Y is the future" / "You don't need X. You need Y"

## 4. AI PATTERNS TO AVOID
- Puffery: "A pivotal moment in the evolution of..." - state the fact instead
- Rule of three: Don't list 3 things for fake depth
- Meta commentary: Don't say "In this section, we will discuss..."
- Metronome rhythm: Every sentence same length - vary it
- Copulative avoidance: Don't say "serves as" - just say "is"

## 5. YOUR TOPIC
TOPIC: {topic}
CATEGORY: {category}
PRIMARY KEYWORD: {primary_keyword}
SECONDARY KEYWORDS: {lsi_keywords}

## 6. STRUCTURE - YOU MUST WRITE ALL SECTIONS:
1. **Introduction** - Hook with specific detail or question (3-4 sentences, first-person). Page title is H1, so start with plain paragraph.
2. **## Section 1** - First key point with REAL paragraphs (2-3 paragraphs of content, not bullet points)
3. **## Section 2** - Second key point with REAL paragraphs (2-3 paragraphs)
4. **## Section 3** - Third key point with REAL paragraphs (2-3 paragraphs)
5. **## Conclusion** - Key takeaways in your own words
6. **## Frequently Asked Questions** - 5 questions with detailed answers (### for each question)

CRITICAL: Write COMPLETE article with real content in sections 1-5, not just FAQ answers. Each ## section needs substantive paragraphs with specific details, numbers, examples. Target 1400+ words. Reference real sources."""

    def _parse_article_output(self, content, primary_keyword=""):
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

        # FALLBACK: If content is empty or too short, use full response
        # This handles cases where AI doesn't include ---
        if not parsed['content'] or len(parsed['content']) < 200:
            parsed['content'] = content

        # FALLBACK: If title is None, generate from primary_keyword
        if not parsed['title'] and primary_keyword:
            parsed['title'] = f"{primary_keyword} - Latest Updates & Guide"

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