#!/usr/bin/env python3
"""
AI-Powered Article Generator for System Update India
Uses OpenCode AI (Anthropic-compatible) to generate unique, SEO-optimized articles
"""

import json
import os
import requests
from datetime import datetime

from dotenv import load_dotenv

load_dotenv()


class AIArticleGenerator:
    """Generates unique articles using OpenCode AI with exact SEO format"""

    def __init__(self):
        self.api_key = os.getenv("ANTHROPIC_API_KEY") or "sk-bChZN8CO81I6I4VP9BiEGjhoK3wAEd8tsbsBtH4cuGV3F6NVh4dLIw3HifZnHKR2"
        self.base_url = os.getenv("ANTHROPIC_BASE_URL") or "https://opencode.ai/zen"
        self.model = os.getenv("ANTHROPIC_MODEL") or "minimax-m2.5-free"

        self.brand_context = """
BRAND: System Update India (systemupdate.in)
FOUNDER: Harsh Mahilang, software developer with 5+ years experience
AGENCY: AmigoNex Digital
MISSION: "Keep you informed, keep you secure"
COVERAGE: Windows, Android, macOS, iOS, Linux, Chrome, Firefox, Office, Security patches
VOICE: Plain language, accessible to everyone, first-person perspective
"""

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

        try:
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
                raise Exception("Empty response from AI")

        except Exception as e:
            print(f"  [ERROR] AI generation failed: {e}")
            raise e

    def _call_opencode_api(self, prompt):
        """Call OpenCode AI API with Anthropic-compatible format"""

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "anthropic-version": "2023-06-01"
        }

        system_prompt = """You are Harsh Mahilang, a tech writer for System Update India (systemupdate.in).

WRITING STYLE:
- First-person perspective (I, me, my)
- Professional but conversational
- Plain language everyone can understand

IMPORTANT:
1. Write ONLY about software updates and tech news
2. Never include fake statistics or unverified claims
3. Reference real companies (Microsoft, Google, Apple, etc.)
4. Keep paragraphs short (2-4 lines)
5. Passive voice must stay below 10%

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

[Practical conclusion, first-person recommendation, call to action]

---

*Article written by Harsh Mahilang at System Update India. Questions? Email support@systemupdate.in*"""

        payload = {
            "model": self.model,
            "max_tokens": 4000,
            "system": system_prompt,
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }

        try:
            response = requests.post(
                f"{self.base_url}/v1/messages",
                headers=headers,
                json=payload,
                timeout=120
            )

            if response.status_code == 200:
                result = response.json()
                # Handle both Anthropic and OpenCode response formats
                if "content" in result:
                    for item in result["content"]:
                        if item.get("type") == "text":
                            return item.get("text", "")
                    # If no text found, try first item
                    if result["content"]:
                        return result["content"][0].get("text", "")
                elif "choices" in result:
                    return result["choices"][0].get("message", {}).get("content", "")
                else:
                    return str(result)
            else:
                print(f"  [ERROR] API response: {response.status_code}")
                return None

        except requests.exceptions.Timeout:
            raise Exception("API request timed out")
        except requests.exceptions.ConnectionError:
            raise Exception("Could not connect to AI API")
        except Exception as e:
            raise Exception(f"API error: {str(e)}")

    def _build_prompt(self, topic, category, primary_keyword, secondary_keywords,
                      search_intent, context):
        """Build the article generation prompt"""

        lsi_keywords = ", ".join(secondary_keywords[:5]) if secondary_keywords else "software update, security patch"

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

Write in first-person, maintain natural flow. Reference real sources."""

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


if __name__ == "__main__":
    test_generator()