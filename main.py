#!/usr/bin/env python3
"""
System Update India - Fully Automated Blogging System
AI Research → AI Article → Auto Publish
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List

import requests
from dotenv import load_dotenv

load_dotenv()

from research_agent import ResearchAgent
from ai_article_generator import AIArticleGenerator
from wordpress_publisher import WordPressPublisher
from seo_audit import SEOAuditor


class AutoBlogSystem:
    """Fully automated blogging system"""

    def __init__(self, config_path="config.json"):
        with open(config_path, 'r') as f:
            self.config = json.load(f)

        # Initialize components
        self.researcher = ResearchAgent()
        self.generator = AIArticleGenerator()
        self.publisher = WordPressPublisher(self.config['wordpress'])
        self.auditor = SEOAuditor()

        self.log_file = Path("logs/blog_automation.log")
        self.log_file.parent.mkdir(exist_ok=True)

    def log(self, message: str, level: str = "INFO"):
        """Log message to file and console"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] [{level}] {message}"

        print(log_entry)

        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(log_entry + "\n")

    def auto_mode(self, platforms: list = None, limit: int = 5, auto_publish: bool = True):
        """
        Fully automated mode: research → generate → publish

        Args:
            platforms: List of platforms to cover (None = all)
            limit: Maximum articles to generate
            auto_publish: If True, publish automatically; if False, save locally
        """
        self.log("=" * 50)
        self.log("STARTING AUTO MODE")
        self.log("=" * 50)

        # Step 1: AI Research
        self.log("Step 1: AI Researching latest updates...")
        research_result = self.researcher.research_latest_updates(platforms=platforms, limit=limit)

        topics = research_result.get("topics", [])

        if not topics:
            self.log("No topics found. Exiting.", "WARNING")
            return

        self.log(f"Found {len(topics)} topics to cover")

        # Step 2: Generate and optionally publish each topic
        results = []

        for i, topic in enumerate(topics, 1):
            self.log("-" * 50)
            self.log(f"Processing topic {i}/{len(topics)}: {topic.get('title', 'Unknown')}")

            try:
                result = self._process_topic(topic, auto_publish=auto_publish)
                results.append(result)
                self.log(f"Topic {i} completed successfully")
            except Exception as e:
                self.log(f"Topic {i} failed: {e}", "ERROR")
                results.append({"success": False, "topic": topic.get('title'), "error": str(e)})

        # Summary
        self.log("=" * 50)
        self.log("AUTO MODE COMPLETE")
        self.log("=" * 50)

        success_count = sum(1 for r in results if r.get("success", False))
        self.log(f"Success: {success_count}/{len(results)}")

        for r in results:
            if r.get("success"):
                self.log(f"  [OK] {r.get('title', 'N/A')} - {r.get('url', 'Local only')}")
            else:
                self.log(f"  [FAIL] {r.get('topic', 'Unknown')}: {r.get('error', 'N/A')}", "ERROR")

        return results

    def _process_topic(self, topic: Dict, auto_publish: bool = True) -> Dict:
        """Process a single topic: generate article and publish"""

        title = topic.get('title', '')
        category = topic.get('category', 'Tech Updates')

        # Step 2: Generate Article
        self.log("Step 2: Generating article with AI...")

        article_data = self.generator.generate(
            topic=title,
            category=category,
            primary_keyword=title,
            secondary_keywords=self._extract_keywords(topic),
            search_intent="informational",
            context=topic.get('summary', ''),
            author=self.config['default_author']
        )

        self.log(f"Article generated: {article_data['word_count']} words")

        # Step 3: SEO Audit
        self.log("Step 3: Running SEO audit...")

        audit_result = self.auditor.analyze(
            keyword=title,
            content=article_data['content'][:1400]
        )

        self.log(f"SEO Score: {audit_result['overall']}/100, E-E-A-T: {audit_result['eeat']}/100")

        # Step 4: Publish or Save Locally
        self.log("Step 4: Saving article...")

        # Save locally first
        filepath = self._save_locally(article_data, audit_result)
        self.log(f"Saved locally: {filepath}")

        result = {
            "success": True,
            "title": title,
            "word_count": article_data['word_count'],
            "seo_score": audit_result['overall'],
            "filepath": str(filepath),
            "url": None
        }

        if auto_publish:
            self.log("Step 5: Publishing to WordPress...")

            pub_result = self.publisher.publish(article_data)

            if pub_result.get("success"):
                result["url"] = pub_result.get("url")
                self.log(f"Published: {pub_result.get('url')}")
            else:
                self.log(f"Publish failed: {pub_result.get('error', 'Unknown')}", "WARNING")

        return result

    def _extract_keywords(self, topic: Dict) -> List[str]:
        """Extract secondary keywords from topic"""
        keywords = []

        # From key points
        for point in topic.get('key_points', [])[:3]:
            keywords.append(point)

        # From category
        keywords.append(topic.get('category', ''))

        return keywords[:5]

    def _save_locally(self, article_data: Dict, audit_result: Dict) -> Path:
        """Save article as markdown file"""

        output_dir = Path(self.config.get('output_dir', 'articles'))
        output_dir.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        slug = article_data['slug']
        filename = f"{timestamp}_{slug}.md"

        filepath = output_dir / filename

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"---\n")
            f.write(f"title: {article_data['title']}\n")
            f.write(f"meta_title: {audit_result['meta_title']}\n")
            f.write(f"meta_desc: {audit_result['meta_desc']}\n")
            f.write(f"slug: {slug}\n")
            f.write(f"tags: {', '.join(audit_result['tags'])}\n")
            f.write(f"category: {article_data['category']}\n")
            f.write(f"author: {article_data['author']}\n")
            f.write(f"word_count: {article_data['word_count']}\n")
            f.write(f"ai_generated: true\n")
            f.write(f"seo_scores:\n")
            f.write(f"  overall: {audit_result['overall']}\n")
            f.write(f"  eeat: {audit_result['eeat']}\n")
            f.write(f"  readability: {audit_result['readability']}\n")
            f.write(f"generated_at: {datetime.now().isoformat()}\n")
            f.write(f"---\n\n")
            f.write(article_data['content'])

        return filepath

    def research_only(self, platforms: list = None, limit: int = 5) -> Dict:
        """Research only mode - show topics without generating articles"""
        self.log("Starting research mode (no article generation)...")

        result = self.researcher.research_latest_updates(platforms=platforms, limit=limit)

        print("\n" + "=" * 60)
        print("RESEARCH RESULTS")
        print("=" * 60)

        topics = result.get("topics", [])

        if not topics:
            print("No topics found.")
            return result

        for i, topic in enumerate(topics, 1):
            print(f"\n{i}. {topic.get('title', 'N/A')}")
            print(f"   Status: {topic.get('status', 'N/A')}")
            print(f"   Urgency: {topic.get('urgency', 'N/A')}")
            print(f"   Category: {topic.get('category', 'N/A')}")
            print(f"   Summary: {topic.get('summary', 'N/A')}")
            print(f"   Key Points: {', '.join(topic.get('key_points', []))}")
            print(f"   Sources: {', '.join(topic.get('sources', []))}")

        print("\n" + "=" * 60)
        print(f"Total: {len(topics)} topics")
        print("=" * 60)

        return result

    def generate_single(self, topic: str, auto_publish: bool = True) -> Dict:
        """Generate single article for specific topic"""
        self.log(f"Generating article for: {topic}")

        topic_data = {
            "title": topic,
            "summary": "",
            "key_points": [],
            "category": self._detect_category(topic)
        }

        result = self._process_topic(topic_data, auto_publish=auto_publish)

        print("\n" + "=" * 60)
        print("GENERATION COMPLETE")
        print("=" * 60)
        print(f"Title: {result.get('title')}")
        print(f"Words: {result.get('word_count')}")
        print(f"SEO Score: {result.get('seo_score')}")
        if result.get('url'):
            print(f"URL: {result.get('url')}")
        print(f"Saved: {result.get('filepath')}")

        return result

    def _detect_category(self, topic: str) -> str:
        """Detect category from topic"""
        topic_lower = topic.lower()

        categories = {
            "windows": "Windows Updates",
            "android": "Android Updates",
            "macos": "macOS Updates",
            "ios": "iOS Updates",
            "iphone": "iOS Updates",
            "ipad": "iPad Updates",
            "linux": "Linux Updates",
            "ubuntu": "Linux Updates",
            "chrome": "Browser Updates",
            "firefox": "Browser Updates",
            "office": "Office Updates",
            "security": "Security News"
        }

        for keyword, category in categories.items():
            if keyword in topic_lower:
                return category

        return "Tech Updates"


def main():
    """CLI interface for the auto blogging system"""

    print("=" * 60)
    print("  SYSTEM UPDATE INDIA - AUTO BLOGGING SYSTEM")
    print("  AI Research + AI Article + Auto Publish")
    print("=" * 60)

    # Parse arguments
    args = sys.argv[1:]

    system = AutoBlogSystem()

    if not args:
        # Interactive mode
        print("\nSelect mode:")
        print("1. Auto Mode (Research + Generate + Publish)")
        print("2. Research Only")
        print("3. Generate Single Article")
        print("4. Help")

        choice = input("\nChoice (1-4): ").strip()

        if choice == '1':
            platforms = input("Platforms (comma-separated, Enter for all): ").strip()
            platforms = [p.strip() for p in platforms.split(',')] if platforms else None

            auto = input("Auto-publish to WordPress? (y/n): ").strip().lower() != 'n'

            system.auto_mode(platforms=platforms, limit=5, auto_publish=auto)

        elif choice == '2':
            platforms = input("Platforms (comma-separated, Enter for all): ").strip()
            platforms = [p.strip() for p in platforms.split(',')] if platforms else None

            system.research_only(platforms=platforms, limit=5)

        elif choice == '3':
            topic = input("Topic: ").strip()
            if topic:
                auto = input("Auto-publish? (y/n): ").strip().lower() != 'n'
                system.generate_single(topic, auto_publish=auto)

        else:
            show_help()

    else:
        # Command line mode
        if args[0] == '--auto':
            # Auto mode
            auto = '--no-publish' not in args

            platforms = None
            for i, arg in enumerate(args):
                if arg == '--platforms' and i + 1 < len(args):
                    platforms = args[i + 1].split(',')

            system.auto_mode(platforms=platforms, limit=5, auto_publish=auto)

        elif args[0] == '--research':
            # Research only
            platforms = None
            for i, arg in enumerate(args):
                if arg == '--platforms' and i + 1 < len(args):
                    platforms = args[i + 1].split(',')

            system.research_only(platforms=platforms, limit=5)

        elif args[0] == '--topic':
            # Single topic
            if len(args) > 1:
                topic = args[1]
                auto = '--no-publish' not in args
                system.generate_single(topic, auto_publish=auto)
            else:
                print("Error: --topic requires a topic name")
                print("Example: python main.py --topic 'Windows 11 Update'")

        elif args[0] == '--help':
            show_help()

        else:
            show_help()


def show_help():
    """Display help message"""
    print("""
SYSTEM UPDATE INDIA - AUTO BLOGGING SYSTEM

USAGE:
  python main.py [OPTIONS]

OPTIONS:
  --auto               Run fully automated: research + generate + publish
  --research           Research only (show topics, don't generate)
  --topic <name>       Generate single article for topic
  --platforms <list>   Comma-separated list of platforms
                       Options: windows, android, macos, ios, linux, chrome, firefox, office
  --no-publish         Save locally only (don't publish to WordPress)
  --help               Show this help message

EXAMPLES:
  # Fully automated (research + publish)
  python main.py --auto

  # Research only
  python main.py --research

  # Research Windows + Android only
  python main.py --research --platforms windows,android

  # Generate specific topic
  python main.py --topic "Windows 11 May 2026 Update"

  # Generate and save locally (no publish)
  python main.py --topic "Android Security Update" --no-publish

MODES:
  Auto Mode:     AI researches updates, generates articles, auto-publishes
  Research Mode: AI researches, shows topics, you choose what to generate
  Topic Mode:    You provide topic, AI generates, you choose to publish

FILES:
  articles/     Local markdown backups
  logs/         Execution logs

CONFIG:
  Edit config.json to change default settings
  Edit .env to set API keys
""")


if __name__ == "__main__":
    main()