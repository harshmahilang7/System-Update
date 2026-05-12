#!/usr/bin/env python3
"""
Web Scraper for Tech News
Scrapes actual news from tech sources
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List, Dict, Optional
import re


class TechNewsScraper:
    """Scrapes latest tech news from various sources"""

    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }

        self.sources = {
            "windows": [
                "https://blogs.windows.com/",
                "https://learn.microsoft.com/en-us/windows/",
            ],
            "android": [
                "https://android-developers.googleblog.com/",
                "https://source.android.com/docs",
            ],
            "apple": [
                "https://www.apple.com/newsroom/",
            ],
            "chrome": [
                "https://chromereleases.googleblog.com/",
            ],
            "firefox": [
                "https://www.mozilla.org/en-US/firefox/releases/",
            ],
            "linux": [
                "https://kernel.org/",
            ]
        }

    def scrape_news(self, platform: str = "windows", limit: int = 5) -> List[Dict]:
        """
        Scrape latest news for a specific platform.

        Args:
            platform: Platform to scrape (windows, android, apple, chrome, firefox, linux)
            limit: Maximum number of news items to return

        Returns:
            List of news items with title, summary, date, source
        """
        news = []

        source_urls = self.sources.get(platform, [])

        for url in source_urls:
            try:
                items = self._scrape_source(url, platform, limit)
                news.extend(items)
            except Exception as e:
                print(f"[WARNING] Failed to scrape {url}: {e}")

        return news[:limit]

    def _scrape_source(self, url: str, platform: str, limit: int) -> List[Dict]:
        """Scrape a single news source"""
        items = []

        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'html.parser')

            # Try to find news articles/posts
            articles = soup.find_all(['article', 'div'], class_=re.compile(r'post|article|item|entry', re.I))

            for article in articles[:limit]:
                item = self._parse_article(article, url, platform)
                if item:
                    items.append(item)

            # If no structured articles found, try links
            if not items:
                links = soup.find_all('a', href=True)
                for link in links[:limit]:
                    text = link.get_text(strip=True)
                    if len(text) > 20 and len(text) < 200:
                        items.append({
                            "title": text,
                            "summary": f"News from {url}",
                            "source": url,
                            "date": datetime.now().isoformat(),
                            "platform": platform,
                            "url": link.get('href', '')
                        })

        except Exception as e:
            print(f"[ERROR] Scraping {url}: {e}")

        return items

    def _parse_article(self, article, source_url: str, platform: str) -> Optional[Dict]:
        """Parse a single article element"""

        try:
            # Try to find title
            title_elem = article.find(['h1', 'h2', 'h3', 'a'])
            title = title_elem.get_text(strip=True) if title_elem else ""

            if not title or len(title) < 10:
                return None

            # Try to find summary/excerpt
            summary_elem = article.find(['p', 'div'], class_=re.compile(r'excerpt|summary|desc', re.I))
            summary = summary_elem.get_text(strip=True) if summary_elem else ""

            # Try to find date
            date_elem = article.find(['time', 'span', 'div'], class_=re.compile(r'date|time', re.I))
            date = date_elem.get_text(strip=True) if date_elem else ""

            # Find link
            link_elem = article.find('a', href=True)
            link = link_elem.get('href', '') if link_elem else ""

            if link and not link.startswith('http'):
                from urllib.parse import urljoin
                link = urljoin(source_url, link)

            return {
                "title": title,
                "summary": summary[:200] if summary else "",
                "source": source_url,
                "date": date,
                "platform": platform,
                "url": link
            }

        except Exception:
            return None

    def scrape_all_platforms(self, limit_per_platform: int = 3) -> List[Dict]:
        """Scrape news from all configured platforms"""

        all_news = []

        for platform in self.sources.keys():
            print(f"[SCRAPER] Scraping {platform}...")
            news = self.scrape_news(platform, limit_per_platform)
            all_news.extend(news)

        return all_news


def test_scraper():
    """Test the scraper"""
    scraper = TechNewsScraper()

    print("=" * 60)
    print("TESTING TECH NEWS SCRAPER")
    print("=" * 60)

    # Test Windows news
    print("\n[TEST] Scraping Windows news...")
    news = scraper.scrape_news("windows", limit=3)

    print(f"\n[RESULT] Found {len(news)} items")

    for item in news:
        print(f"\n  Title: {item.get('title', 'N/A')[:80]}")
        print(f"  Source: {item.get('source', 'N/A')}")
        print(f"  Summary: {item.get('summary', 'N/A')[:100]}...")


if __name__ == "__main__":
    test_scraper()