#!/usr/bin/env python3
"""
AI Research Agent for System Update India
Combines web scraping + AI for comprehensive research
"""

import json
import os
import requests
from datetime import datetime
from typing import List, Dict, Optional

from dotenv import load_dotenv

load_dotenv()


class ResearchAgent:
    """AI-powered research agent that combines web scraping with AI analysis"""

    def __init__(self):
        self.api_key = os.getenv("ANTHROPIC_API_KEY") or "sk-bChZN8CO81I6I4VP9BiEGjhoK3wAEd8tsbsBtH4cuGV3F6NVh4dLIw3HifZnHKR2"
        self.base_url = os.getenv("ANTHROPIC_BASE_URL") or "https://opencode.ai/zen"
        self.model = os.getenv("ANTHROPIC_MODEL") or "minimax-m2.5-free"

        self.platforms = {
            # Windows - Official + Top Competitors
            "windows": {
                "name": "Windows",
                "sources": [
                    "https://blogs.windows.com/",
                    "https://learn.microsoft.com/en-us/windows/",
                    "https://support.microsoft.com/en-us/windows",
                ],
                "keywords": ["windows", "windows 11", "windows 10", "patch tuesday", "cumulative update"]
            },
            "windows_competitors": {
                "name": "Windows News",
                "sources": [
                    "https://www.windowscentral.com/",
                    "https://www.bleepingcomputer.com/",
                    "https://www.howtogeek.com/",
                    "https://www.neowin.net/",
                    "https://www.ghacks.net/",
                    "https://www.thewindowsclub.com/",
                    "https://www.windowslatest.com/",
                    "https://www.pureinfotech.com/",
                    "https://www.windowsreport.com/",
                    "https://www.winbuzzer.com/",
                    "https://www.intowindows.com/",
                    "https://www.appuals.com/",
                    "https://nerdschalk.com/",
                    "https://www.majorgeeks.com/",
                    "https://helpdeskgeek.com/",
                    "https://www.makeuseof.com/",
                ],
                "keywords": ["windows 11", "windows 12", "microsoft update", "windows fix", "patch tuesday"]
            },
            # Android - Official + Top Sites
            "android": {
                "name": "Android",
                "sources": [
                    "https://android-developers.googleblog.com/",
                    "https://source.android.com/docs",
                ],
                "keywords": ["android", "google pixel", "android update", "security patch"]
            },
            "android_competitors": {
                "name": "Android News",
                "sources": [
                    "https://www.xda-developers.com/",
                    "https://www.androidpolice.com/",
                    "https://9to5google.com/",
                    "https://www.androidauthority.com/",
                    "https://www.sammobile.com/news/",
                    "https://www.gsmarena.com/news.php3",
                    "https://www.gizmochina.com/",
                    "https://www.androidheadlines.com/",
                    "https://www.rootmygalaxy.com/",
                    "https://www.themobileindian.com/",
                    "https://www.piunikaweb.com/",
                    "https://www.droidwin.com/",
                    "https://www.getdroidtips.com/",
                    "https://nashvillechatter.com/",
                    "https://www.huaweicentral.com/",
                    "https://xiaomiui.net/",
                ],
                "keywords": ["android 16", "pixel update", "galaxy s25", "android security patch"]
            },
            # iOS / Apple
            "ios": {
                "name": "iOS",
                "sources": [
                    "https://www.apple.com/newsroom/",
                ],
                "keywords": ["ios", "iphone", "ipad", "ipad os"]
            },
            "apple_competitors": {
                "name": "Apple News",
                "sources": [
                    "https://9to5mac.com/",
                    "https://www.macrumors.com/",
                    "https://appleinsider.com/",
                    "https://www.imore.com/",
                    "https://www.cultofmac.com/",
                    "https://www.phonearena.com/",
                ],
                "keywords": ["ios 19", "iphone 17", "apple update", "macos 26"]
            },
            # Linux / Open Source
            "linux": {
                "name": "Linux",
                "sources": [
                    "https://kernel.org/",
                    "https://ubuntu.com/blog",
                ],
                "keywords": ["linux", "ubuntu", "kernel", "distribution"]
            },
            "linux_competitors": {
                "name": "Linux News",
                "sources": [
                    "https://www.omgubuntu.co.uk/",
                    "https://itsfoss.com/",
                    "https://linuxuprising.com/",
                    "https://www.ghacks.net/category/linux/",
                    "https://www.linuxuprising.com/",
                    "https://www.betanews.com/",
                ],
                "keywords": ["ubuntu 26.04", "linux kernel", "linux mint", "fedora"]
            },
            # Browsers
            "chrome": {
                "name": "Chrome",
                "sources": [
                    "https://chromereleases.googleblog.com/",
                ],
                "keywords": ["chrome", "google chrome", "browser"]
            },
            "browser_competitors": {
                "name": "Browser News",
                "sources": [
                    "https://chromestory.com/",
                    "https://chromeunboxed.com/",
                    "https://www.mozilla.org/en-US/firefox/releases/",
                    "https://vivaldi.com/blog/",
                    "https://brave.com/blog/",
                    "https://www.techrepublic.com/",
                    "https://www.arstechnica.com/",
                ],
                "keywords": ["chrome update", "firefox", "edge", "vivaldi", "brave browser"]
            },
            # Security
            "security": {
                "name": "Security",
                "sources": [
                    "https://msrc.microsoft.com/update-guide",
                    "https://source.android.com/security/bulletin",
                ],
                "keywords": ["security patch", "vulnerability", "cve", "malware"]
            },
            "security_competitors": {
                "name": "Security News",
                "sources": [
                    "https://thehackernews.com/",
                    "https://krebsonsecurity.com/",
                    "https://www.bleepingcomputer.com/news/security/",
                    "https://www.cyberscoop.com/",
                    "https://www.darkreading.com/",
                ],
                "keywords": ["security breach", "malware", "ransomware", "phishing", "cve"]
            },
            # Indian Tech
            "indian_tech": {
                "name": "Indian Tech",
                "sources": [
                    "https://fossbytes.com/",
                    "https://www.beebom.com/",
                    "https://www.techviral.com/",
                    "https://www.gadgets-to-use.com/",
                    "https://www.techwiser.com/",
                    "https://www.techpp.com/",
                    "https://www.guidingtech.com/",
                    "https://www.mysmartprice.com/",
                    "https://www.gadgets360.com/",
                    "https://www.91mobiles.com/",
                    "https://www.smartprix.com/",
                    "https://www.indiashots.com/",
                    "https://www.indiatoday.in/technology",
                ],
                "keywords": ["india", "smartphone launch", "budget phone", "tech news india"]
            },
            # Samsung / OnePlus / Xiaomi
            "mobile_brands": {
                "name": "Mobile Brands",
                "sources": [
                    "https://news.samsung.com/in/",
                    "https://community.oneplus.com/",
                    "https://in.nothing.tech/",
                    "https://www.mi.com/",
                    "https://www.sammyfans.com/",
                    "https://www.piunikaweb.com/",
                ],
                "keywords": ["samsung galaxy", "oneplus", "nothing phone", "redmi", "poco"]
            },
            # Hardware / Drivers
            "hardware": {
                "name": "Hardware & Drivers",
                "sources": [
                    "https://www.tomshardware.com/",
                    "https://www.techpowerup.com/",
                    "https://www.anandtech.com/",
                ],
                "keywords": ["nvidia", "amd", "intel", "gpu", "cpu", "driver update"]
            },
            # Troubleshooting / Fixes
            "fixes": {
                "name": "Tech Fixes",
                "sources": [
                    "https://www.minitool.com/",
                    "https://www.easeus.com/",
                    "https://www.partitionwizard.com/",
                    "https://www.softwarekeep.com/blog/",
                ],
                "keywords": ["fix", "tutorial", "how to", "troubleshoot", "repair"]
            },
            # Office
            "office": {
                "name": "Microsoft Office",
                "sources": [
                    "https://learn.microsoft.com/en-us/officeupdates/",
                ],
                "keywords": ["office", "microsoft 365", "word", "excel", "powerpoint"]
            }
        }

        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }

    def research_latest_updates(self, platforms: List[str] = None, limit: int = 5) -> Dict:
        """
        Research latest and upcoming tech updates.
        Combines web scraping with AI analysis.

        Args:
            platforms: List of platforms to research. If None, research all.
            limit: Maximum number of topics to return.

        Returns:
            Dict with topics, research_date, platforms_covered
        """
        print("[RESEARCH] Starting research for latest tech updates...")

        if platforms is None:
            platforms = list(self.platforms.keys())

        # Step 1: Scrape actual news from web
        scraped_news = self._scrape_news(platforms, limit * 2)

        print(f"[RESEARCH] Scraped {len(scraped_news)} news items from web")

        # Step 2: Use AI to process and enhance the research
        processed_topics = self._ai_process_news(scraped_news, limit)

        print(f"[RESEARCH] AI processed into {len(processed_topics)} article topics")

        result = {
            "topics": processed_topics[:limit],
            "research_date": datetime.now().isoformat(),
            "platforms_covered": platforms,
            "total_scraped": len(scraped_news),
            "sources_used": list(set([n.get('source', '') for n in scraped_news]))
        }

        return result

    def _scrape_news(self, platforms: List[str], limit_per_platform: int = 3) -> List[Dict]:
        """Scrape news from web sources - FAST mode with recency prioritization"""

        all_news = []
        target_count = limit_per_platform * len(platforms) * 2  # Get enough news

        for platform in platforms:
            if platform not in self.platforms:
                continue

            # Early exit if we have enough
            if len(all_news) >= target_count:
                break

            platform_info = self.platforms[platform]
            sources = platform_info.get("sources", [])

            # Only scrape first 3 sources per platform (fastest ones)
            for source in sources[:3]:
                if len(all_news) >= target_count:
                    break

                try:
                    news = self._scrape_source(source, platform)
                    all_news.extend(news[:limit_per_platform])
                    print(f"[SCRAPER] {platform}: {len(news)} from {source[:40]}...")
                except Exception as e:
                    print(f"[WARNING] Failed: {source[:40]}")

        # Sort by recency (newest first) - PRIORITY UPGRADE
        all_news = self._sort_by_recency(all_news)

        return all_news

    def _scrape_source(self, url: str, platform: str) -> List[Dict]:
        """Scrape a single news source - with date extraction for recency"""
        news = []

        try:
            response = requests.get(url, headers=self.headers, timeout=5)  # Fast timeout
            response.raise_for_status()

            # Simple parsing - look for article-like content
            text = response.text

            # Try to extract meaningful titles and summaries
            import re

            # Look for headlines
            title_pattern = r'<h[123][^>]*>([^<]+)</h[123]>'
            titles = re.findall(title_pattern, text, re.IGNORECASE)

            # Look for paragraphs
            para_pattern = r'<p[^>]*>([^<]+)</p>'
            paras = re.findall(para_pattern, text, re.IGNORECASE)

            # Try to extract dates from meta tags, time elements, or common date patterns
            date_patterns = [
                r'<time[^>]*datetime="([^"]+)"',
                r'<meta[^>]*content="([^"]+)"[^>]*name="(?:publication_date|date|pubdate)"',
                r'datetime="([^"]+)"',
                r'(\d{4}-\d{2}-\d{2})',
                r'(\d{1,2}/\d{1,2}/\d{4})',
            ]

            extracted_dates = []
            for pattern in date_patterns:
                dates = re.findall(pattern, text, re.IGNORECASE)
                extracted_dates.extend(dates)

            # Clean and filter
            for title in titles[:10]:
                title = title.strip()
                if len(title) > 15 and len(title) < 200:
                    # Find a related paragraph
                    summary = ""
                    for para in paras:
                        para = para.strip()
                        if len(para) > 50 and any(kw in para.lower() for kw in self.platforms[platform]["keywords"]):
                            summary = para[:150]
                            break

                    # Try to parse a date
                    parsed_date = None
                    for date_str in extracted_dates[:3]:
                        try:
                            # Try ISO format first
                            if '-' in date_str and len(date_str) >= 10:
                                parsed_date = datetime.fromisoformat(date_str[:10])
                                break
                        except:
                            pass

                    # Use parsed date or default to now
                    news_date = parsed_date.isoformat() if parsed_date else datetime.now().isoformat()

                    news.append({
                        "title": title,
                        "summary": summary,
                        "source": url,
                        "date": news_date,
                        "platform": platform
                    })

        except Exception as e:
            print(f"[ERROR] Scrape error: {str(e)[:50]}")

        return news

    def _sort_by_recency(self, news: List[Dict]) -> List[Dict]:
        """Sort news by recency - newest first. Priority upgrade."""

        def get_priority_score(item):
            """Higher score = more recent = higher priority"""
            score = 0
            date_str = item.get('date', '')
            status = item.get('status', '').lower()

            # Parse the date if available
            try:
                if date_str:
                    item_date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    # Compare to now
                    hours_ago = (datetime.now() - item_date.replace(tzinfo=None)).total_seconds() / 3600

                    # Score based on age (newer = higher)
                    if hours_ago < 1:  # Last hour
                        score += 100
                    elif hours_ago < 6:  # Last 6 hours
                        score += 80
                    elif hours_ago < 24:  # Last day
                        score += 60
                    elif hours_ago < 48:  # Last 2 days
                        score += 40
                    elif hours_ago < 72:  # Last 3 days
                        score += 20
                    elif hours_ago < 168:  # Last week
                        score += 10
                    else:
                        score += 0
            except:
                score += 5  # Default for unparseable dates

            # "released" status gets priority over "upcoming"
            if status == 'released':
                score += 5
            elif status == 'upcoming':
                score += 2

            # High urgency gets boost
            urgency = item.get('urgency', '').lower()
            if urgency == 'high':
                score += 3

            return score

        # Sort by priority score (descending - highest first)
        return sorted(news, key=get_priority_score, reverse=True)

    def _ai_process_news(self, scraped_news: List[Dict], limit: int) -> List[Dict]:
        """Use AI to process scraped news into article-ready topics - PRIORITIZES RECENCY"""

        if not scraped_news:
            # Fall back to AI-only research if scraping failed
            return self._ai_research_fallback(limit)

        # Build prompt with scraped data - sorted by recency already
        news_summary = "\n".join([
            f"- {n.get('title', 'N/A')}: {n.get('summary', 'N/A')[:100]}... [Source: {n.get('source', '')}, Date: {n.get('date', 'recent')}]"
            for n in scraped_news[:20]
        ])

        prompt = f"""You are a tech news researcher for System Update India (systemupdate.in).

CRITICAL: Prioritize the MOST RECENT news first! The items are sorted by recency - focus on latest releases.

Based on the following scraped news items, create {limit} article-ready topics for System Update India:

{news_summary}

For each topic, provide:
- title: Clear article title (e.g., "Windows 11 May 2026 Update: Everything You Need to Know")
- summary: 2-3 sentence summary of what's happening
- key_points: 3-5 main features or changes to cover
- status: "released" if already available, "upcoming" if expected
- urgency: "high" for security/critical, "medium" for features, "low" for optional
- category: One of: Windows Updates, Android Updates, macOS Updates, iOS Updates, Linux Updates, Browser Updates, Office Updates, Security News
- published_date: If mentioned, the date the news was published (can be empty if not found)

Return as JSON array. Example:
[
  {{
    "title": "Windows 11 May 2026 Cumulative Update Released",
    "summary": "Microsoft has released the May 2026 cumulative update for Windows 11 with 15 security patches and new AI features for Copilot+ PCs.",
    "key_points": ["15 security patches", "New AI features", "Performance improvements", "Fixes for Known Issues"],
    "status": "released",
    "urgency": "high",
    "category": "Windows Updates",
    "published_date": "2026-05-12"
  }}
]"""

        try:
            response = self._call_ai(prompt)
            topics = self._parse_json_response(response)
            return topics if topics else self._ai_research_fallback(limit)
        except Exception as e:
            print(f"[ERROR] AI processing failed: {e}")
            return self._ai_research_fallback(limit)

    def _ai_research_fallback(self, limit: int) -> List[Dict]:
        """Fallback to AI-only research when scraping fails - PRIORITIZE RECENT"""

        print("[RESEARCH] Using AI-only research mode...")

        platforms_list = ", ".join([p["name"] for p in self.platforms.values()])

        prompt = f"""You are a tech news researcher for System Update India (systemupdate.in).

IMPORTANT: Prioritize the MOST RECENT news and updates from May 2026!

Create {limit} article topics about the latest software updates for: {platforms_list}.

Focus on:
- Updates released in the last 1-7 days (May 2026)
- Breaking news and urgent security patches
- Recently announced features/updates

For each topic provide:
- title: Clear article title with the update name
- summary: Brief description of the update
- key_points: Main features/changes
- status: "released" or "upcoming"
- urgency: high/medium/low
- category: Appropriate category
- published_date: The date this was released (in 2026)

Return as JSON array sorted by recency (newest first). Be specific with real update names like "KB5053598", "May 2026 Update", etc."""

        try:
            response = self._call_ai(prompt)
            topics = self._parse_json_response(response)
            return topics if topics else []
        except:
            return []

    def _call_ai(self, prompt: str) -> str:
        """Call OpenCode AI API"""

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "anthropic-version": "2023-06-01"
        }

        payload = {
            "model": self.model,
            "max_tokens": 3000,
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
                if "content" in result:
                    for item in result["content"]:
                        if item.get("type") == "text":
                            return item.get("text", "")
            else:
                print(f"[ERROR] API response: {response.status_code}")
                return ""

        except Exception as e:
            print(f"[ERROR] AI call failed: {e}")
            return ""

    def _parse_json_response(self, text: str) -> List[Dict]:
        """Parse JSON from AI response"""

        try:
            # Try to find JSON in the response
            text = text.strip()

            if text.startswith("["):
                return json.loads(text)

            # Try to find JSON in text
            start = text.find("[")
            end = text.rfind("]") + 1

            if start != -1 and end != -1:
                json_str = text[start:end]
                return json.loads(json_str)

            return []

        except json.JSONDecodeError as e:
            print(f"[WARNING] JSON parse failed: {e}")
            # Try to extract individual topics manually
            return self._extract_topics_fallback(text)

    def _extract_topics_fallback(self, text: str) -> List[Dict]:
        """Fallback extraction when JSON parsing fails"""

        topics = []

        # Try to find topic patterns
        import re

        # Look for numbered items or bullet points
        pattern = r'(?:^|\n)\s*(?:[\d]+\.|[-*])\s*(.+?)(?=\n\s*(?:[\d]+\.|[-*])|$)'

        matches = re.findall(pattern, text, re.DOTALL | re.MULTILINE)

        for match in matches[:5]:
            # Try to extract title from the match
            lines = match.strip().split('\n')
            title = lines[0].strip()

            if len(title) > 10:
                topics.append({
                    "title": title,
                    "summary": " ".join(lines[1:5])[:200] if len(lines) > 1 else "",
                    "key_points": [],
                    "status": "released",
                    "urgency": "medium",
                    "category": "Tech Updates"
                })

        return topics

    def get_breaking_news(self) -> List[Dict]:
        """Get breaking/critical updates that need immediate coverage"""

        print("[RESEARCH] Checking for breaking news...")

        result = self.research_latest_updates(platforms=["windows", "android", "ios"], limit=3)

        # Filter for high urgency items
        breaking = [t for t in result.get("topics", []) if t.get("urgency") == "high"]

        if breaking:
            print(f"[RESEARCH] Found {len(breaking)} breaking updates")
        else:
            print("[RESEARCH] No breaking updates found")

        return breaking

    def generate_article_prompt(self, topic: Dict) -> str:
        """Generate the article prompt for a research topic"""

        title = topic.get("title", "")
        summary = topic.get("summary", "")
        key_points = topic.get("key_points", [])
        category = topic.get("category", "Tech Updates")

        prompt = f"""You are an experienced SEO content writer for System Update (systemupdate.in), India's daily tech update blog.

TOPIC: {title}
SUMMARY: {summary}
KEY FEATURES: {', '.join(key_points) if key_points else 'General update information'}

Write a high-quality article following Google's SEO guidelines including E-E-A-T.

Write in first-person (I, me, my). Professional but conversational tone.

STRUCTURE:
- ## H1 (Title with primary keyword)
- ### H2 sections (4 sections minimum)
- Short paragraphs (2-4 lines)
- 5-question FAQ with H3 headings
- ### Final Thoughts conclusion

SEO: Primary keyword in title, first 100 words, 2-3 H2 headings, conclusion.
Keyword density: 1.5%-2.5%

OUTPUT FORMAT:
TITLE: [SEO-optimized H1]
META_TITLE: [Max 60 chars]
META_DESC: [150-155 chars]
SLUG: [url-friendly]
TAGS: [tag1, tag2, tag3, tag4, tag5]
EEAT_SCORE: Experience/10, Expertise/10, Authority/10, Trust/10

---

[Full article - approximately 1400 words]

### Final Thoughts

[Practical conclusion with recommendation]

---

*Article written by Harsh Mahilang at System Update India. Questions? Email support@systemupdate.in*"""

        return prompt


def test_research():
    """Test the research agent"""
    agent = ResearchAgent()

    print("=" * 60)
    print("TESTING AI RESEARCH AGENT")
    print("=" * 60)

    result = agent.research_latest_updates(platforms=["windows", "android"], limit=5)

    print(f"\n[RESULT] Found {result.get('total_found', len(result.get('topics', [])))} topics")
    print(f"[DATE] {result.get('research_date', 'N/A')}")

    topics = result.get("topics", [])

    for i, topic in enumerate(topics, 1):
        print(f"\n  {i}. {topic.get('title', 'N/A')}")
        print(f"     Status: {topic.get('status', 'N/A')}")
        print(f"     Urgency: {topic.get('urgency', 'N/A')}")
        print(f"     Category: {topic.get('category', 'N/A')}")

    return result


if __name__ == "__main__":
    test_research()