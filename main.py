#!/usr/bin/env python3
"""
System Update India - Fully Automated Blogging System
AI Research -> AI Article -> Auto Publish with Database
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
from post_database import PostDatabase
from higgsfield_connector import HiggsfieldImageGenerator


class AutoBlogSystem:
    """Fully automated blogging system with database tracking and image generation"""

    def __init__(self, config_path="config.json"):
        with open(config_path, 'r') as f:
            self.config = json.load(f)

        # Initialize components
        self.researcher = ResearchAgent()
        self.generator = AIArticleGenerator()
        self.publisher = WordPressPublisher(self.config['wordpress'])
        self.auditor = SEOAuditor()
        self.database = PostDatabase()
        self.image_gen = HiggsfieldImageGenerator()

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
        Fully automated mode: research -> generate -> publish
        Checks database for unique topics to avoid duplicates
        """
        self.log("=" * 50)
        self.log("STARTING AUTO MODE")
        self.log("=" * 50)

        # Step 1: AI Research
        self.log("[STEP 1] AI Researching latest updates...")
        research_result = self.researcher.research_latest_updates(platforms=platforms, limit=limit * 2)

        topics = research_result.get("topics", [])

        if not topics:
            self.log("No topics found. Exiting.", "WARNING")
            return

        # Step 2: Filter out already posted topics
        self.log("[STEP 2] Checking for unique topics...")
        unique_topics = self._filter_unique_topics(topics, limit)

        if not unique_topics:
            self.log("All topics already posted. Try different platforms.", "WARNING")
            return

        self.log(f"Found {len(unique_topics)} unique topics")

        # Step 3: Generate and optionally publish each topic
        results = []

        for i, topic in enumerate(unique_topics, 1):
            self.log("-" * 50)
            self.log(f"[TOPIC {i}/{len(unique_topics)}] {topic.get('title', 'Unknown')}")

            try:
                result = self._process_topic(topic, auto_publish=auto_publish)
                results.append(result)
                self.log(f"Topic {i} completed: {result.get('status', 'unknown')}")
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

    def _filter_unique_topics(self, topics: list, limit: int) -> list:
        """Filter out topics that have already been posted"""
        unique = []

        for topic in topics:
            title = topic.get('title', '')
            keyword = topic.get('title', '')  # Use title as keyword

            # Check if already posted
            if not self.database.post_exists(title=title, keyword=keyword):
                unique.append(topic)

            if len(unique) >= limit:
                break

        return unique

    def _process_topic(self, topic: Dict, auto_publish: bool = True) -> Dict:
        """Process a single topic: generate article and publish"""

        title = topic.get('title', '')
        category = topic.get('category', 'Tech Updates')

        # Step 1: Generate Article
        self.log("[STEP 2] Generating article with AI...")

        article_data = self.generator.generate(
            topic=title,
            category=category,
            primary_keyword=title,
            secondary_keywords=self._extract_keywords(topic),
            search_intent="informational",
            context=topic.get('summary', ''),
            author=self.config['default_author']
        )

        if not article_data:
            self.log("Article generation failed - no content returned", "ERROR")
            return {"success": False, "topic": title, "error": "Article generation failed"}

        self.log(f"Article generated: {article_data.get('word_count', 0)} words")

        # Step 2: SEO Audit
        self.log("[STEP 3] Running SEO audit...")

        content = article_data.get('content', '')
        audit_result = self.auditor.analyze(
            keyword=title,
            content=content[:1400] if content else ''
        )

        self.log(f"SEO Score: {audit_result['overall']}/100, E-E-A-T: {audit_result['eeat']}/100")

        # Step 4: Generate SEO Images (3-5 per article)
        self.log("[STEP 4] Generating SEO images (3-5 per article)...")
        platform = topic.get('platform', article_data.get('platform', 'general'))
        images = self.image_gen.generate_post_images(
            topic=title,
            platform=platform,
            count=4  # 4 images: featured + 3 content images
        )

        if images:
            article_data['images'] = images
            self.log(f"Generated {len(images)} SEO-optimized images")
            for i, img in enumerate(images):
                self.log(f"  [{i+1}] {img.get('filename', 'image')} - {img.get('alt_text', '')[:50]}...")
        else:
            self.log("Image generation failed, continuing without images")
            article_data['images'] = []

        # Step 5: Add to database (mark as draft first)
        self.log("[STEP 4] Adding to database...")

        post_record = {
            'title': title,
            'slug': article_data['slug'],
            'primary_keyword': title,
            'category': category,
            'word_count': article_data['word_count'],
            'seo_score': audit_result['overall'],
            'eeat_score': audit_result['eeat'],
            'status': 'draft',
            'source': 'ai',
            'platform': article_data.get('platform', 'general'),
            'research_data': topic
        }

        db_id = self.database.add_post(post_record)

        if db_id == -1:
            self.log("Post already exists in database, skipping.", "WARNING")
            return {"success": False, "topic": title, "error": "Duplicate post"}

        self.log(f"Added to database (ID: {db_id})")

        # Step 5: Save locally
        self.log("[STEP 6] Saving locally...")
        filepath = self._save_locally(article_data, audit_result)
        self.log(f"Saved: {filepath}")

        result = {
            "success": True,
            "title": title,
            "word_count": article_data['word_count'],
            "seo_score": audit_result['overall'],
            "filepath": str(filepath),
            "images": len(images) if 'images' in dir() else 0,
            "url": None,
            "status": "draft"
        }

        # Validate content before publishing
        if not article_data.get('content') or len(article_data.get('content', '')) < 100:
            self.log(f"Content too short or empty, skipping publish", "WARNING")
            result["status"] = "content_invalid"
            return result

        # Step 6: Publish to WordPress
        if auto_publish:
            self.log("[STEP 7] Publishing to WordPress...")

            try:
                pub_result = self.publisher.publish(article_data)
            except Exception as e:
                import traceback
                self.log(f"Publish error: {e}", "ERROR")
                self.log(traceback.format_exc(), "ERROR")
                return {"success": False, "topic": title, "error": str(e)}

            if pub_result.get("success"):
                result["url"] = pub_result.get("url")
                result["status"] = "published"

                # Update database with WordPress details
                self.database.update_post(db_id, {
                    'wordpress_id': pub_result.get('post_id'),
                    'wordpress_url': pub_result.get('url'),
                    'status': 'published'
                })

                self.log(f"Published: {pub_result.get('url')}")
            else:
                self.log(f"Publish failed: {pub_result.get('error', 'Unknown')}", "WARNING")

        return result

    def _extract_keywords(self, topic: Dict) -> List[str]:
        """Extract secondary keywords from topic"""
        keywords = []

        for point in topic.get('key_points', [])[:3]:
            keywords.append(point)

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
            f.write(f"images:\n")
            for img in article_data.get('images', []):
                f.write(f"  - filename: {img.get('filename', '')}\n")
                f.write(f"    type: {img.get('img_type', '')}\n")
                f.write(f"    alt: {img.get('alt_text', '')}\n")
                f.write(f"    path: {img.get('path', '')}\n")
            f.write(f"generated_at: {datetime.now().isoformat()}\n")
            f.write(f"---\n\n")
            f.write(article_data['content'])

        return filepath

    def research_only(self, platforms: list = None, limit: int = 5) -> Dict:
        """Research only mode - show topics without generating articles"""
        self.log("Starting research mode...")

        result = self.researcher.research_latest_updates(platforms=platforms, limit=limit)

        print("\n" + "=" * 60)
        print("RESEARCH RESULTS")
        print("=" * 60)

        topics = result.get("topics", [])

        if not topics:
            print("No topics found.")
            return result

        # Check which are already posted
        for i, topic in enumerate(topics, 1):
            title = topic.get('title', '')
            is_posted = self.database.post_exists(title=title)

            status_icon = "[POSTED]" if is_posted else "[NEW]"
            print(f"\n{i}. {status_icon} {topic.get('title', 'N/A')}")
            print(f"   Status: {topic.get('status', 'N/A')}")
            print(f"   Urgency: {topic.get('urgency', 'N/A')}")
            print(f"   Category: {topic.get('category', 'N/A')}")
            print(f"   Summary: {topic.get('summary', 'N/A')[:100]}...")

        print("\n" + "=" * 60)
        print(f"Total: {len(topics)} topics")
        new_count = sum(1 for t in topics if not self.database.post_exists(title=t.get('title', '')))
        print(f"New (not posted): {new_count}")
        print("=" * 60)

        return result

    def generate_single(self, topic: str, auto_publish: bool = True) -> Dict:
        """Generate single article for specific topic"""
        self.log(f"Generating article for: {topic}")

        # Check if similar topic already exists
        similar = self.database.check_similar_post(topic)
        if similar:
            self.log(f"SIMILAR post already exists!", "WARNING")
            self.log(f"  Title: {similar.get('title', 'N/A')[:60]}...")
            self.log(f"  Status: {similar.get('status', 'unknown')}")
            if similar.get('url'):
                self.log(f"  URL: {similar.get('url')}")
            self.log("Skipping to avoid duplicate content...")
            return {"success": False, "topic": topic, "error": "Similar post exists", "existing": similar}

        topic_data = {
            "title": topic,
            "summary": "",
            "key_points": [],
            "category": self._detect_category(topic),
            "status": "released",
            "urgency": "medium"
        }

        result = self._process_topic(topic_data, auto_publish=auto_publish)

        print("\n" + "=" * 60)
        print("GENERATION COMPLETE")
        print("=" * 60)
        print(f"Title: {result.get('title')}")
        print(f"Words: {result.get('word_count')}")
        print(f"SEO Score: {result.get('seo_score')}")
        print(f"Status: {result.get('status', 'draft')}")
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

    def show_database_stats(self):
        """Show database statistics"""
        stats = self.database.get_stats()

        print("\n" + "=" * 60)
        print("DATABASE STATUS")
        print("=" * 60)
        print(f"Total Posts: {stats['total_posts']}")
        print(f"Published: {stats['published']}")
        print(f"Drafts: {stats['drafts']}")
        print(f"Keywords Tracked: {stats['keywords_tracked']}")

        if stats['top_categories']:
            print("\nTop Categories:")
            for cat, count in stats['top_categories']:
                print(f"  - {cat}: {count}")

        print("=" * 60)


def main():
    """CLI interface for the auto blogging system"""

    print("=" * 60)
    print("  SYSTEM UPDATE INDIA - AUTO BLOGGING SYSTEM")
    print("  AI Research + AI Article + Auto Publish")
    print("  Database tracking for unique posts")
    print("=" * 60)

    args = sys.argv[1:]
    system = AutoBlogSystem()

    if not args:
        # Interactive mode
        print("\nSelect mode:")
        print("1. Auto Mode (Research + Generate + Publish)")
        print("2. Research Only")
        print("3. Generate Single Article")
        print("4. Database Status")
        print("5. Help")

        choice = input("\nChoice (1-5): ").strip()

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

        elif choice == '4':
            system.show_database_stats()

        else:
            show_help()

    else:
        # Command line mode
        if args[0] == '--auto':
            auto = '--no-publish' not in args
            platforms = None

            for i, arg in enumerate(args):
                if arg == '--platforms' and i + 1 < len(args):
                    platforms = args[i + 1].split(',')

            system.auto_mode(platforms=platforms, limit=5, auto_publish=auto)

        elif args[0] == '--research':
            platforms = None
            for i, arg in enumerate(args):
                if arg == '--platforms' and i + 1 < len(args):
                    platforms = args[i + 1].split(',')

            system.research_only(platforms=platforms, limit=5)

        elif args[0] == '--topic':
            if len(args) > 1:
                topic = args[1]
                auto = '--no-publish' not in args
                system.generate_single(topic, auto_publish=auto)
            else:
                print("Error: --topic requires a topic name")

        elif args[0] == '--status':
            system.show_database_stats()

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
  --auto               Auto mode: research + generate + publish
  --research           Research only (show topics, mark posted ones)
  --topic <name>       Generate single article
  --status             Show database statistics
  --platforms <list>  Comma-separated: windows,android,macos,ios,linux
  --no-publish         Save locally only (don't publish to WordPress)
  --help               Show this help

FEATURES:
  - Database tracking prevents duplicate posts
  - SEO-optimized formatting with FAQ accordion
  - H1/H2/H3 heading hierarchy
  - Auto WordPress publishing

FILES:
  posts.db           Post database (SQLite)
  articles/          Local markdown backups
  logs/              Execution logs

DATABASE:
  python main.py --status  # Show stats
""")


if __name__ == "__main__":
    main()