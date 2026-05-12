#!/usr/bin/env python3
"""
System Update Auto-Blogging System
AI-powered article generation + WordPress publishing
Uses OpenCode AI (Anthropic-compatible API)
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

# Import generators
from article_generator import ArticleGenerator as TemplateGenerator
from ai_article_generator import AIArticleGenerator
from wordpress_publisher import WordPressPublisher
from seo_audit import SEOAuditor


class BlogAutomationSystem:
    def __init__(self, config_path="config.json"):
        with open(config_path, 'r') as f:
            self.config = json.load(f)

        # Check if AI API is available
        self.use_ai = bool(os.getenv("ANTHROPIC_API_KEY") or os.getenv("OPENAI_API_KEY"))

        if self.use_ai:
            print("  🤖 AI mode: OpenCode AI API detected")
            self.generator = AIArticleGenerator()
        else:
            print("  📝 Template mode: Set ANTHROPIC_API_KEY in .env for AI-generated articles")
            self.generator = TemplateGenerator()

        self.publisher = WordPressPublisher(self.config['wordpress'])
        self.auditor = SEOAuditor()

    def generate_article(self, topic, category, keywords, intent="informational", context=""):
        """Generate a unique SEO-optimized article"""
        print(f"\n[1/4] Generating article for: {topic}")

        article_data = self.generator.generate(
            topic=topic,
            category=category,
            primary_keyword=topic,
            secondary_keywords=keywords,
            search_intent=intent,
            context=context,
            author=self.config['default_author']
        )

        print(f"   ✓ Article generated ({article_data['word_count']} words)")
        return article_data

    def audit_article(self, article_data):
        """Perform SEO audit on generated article"""
        print(f"\n[2/4] Running SEO audit...")

        audit_result = self.auditor.analyze(
            keyword=article_data['primary_keyword'],
            content=article_data['content'][:1400]
        )

        print(f"   ✓ Overall score: {audit_result['overall']}/100")
        print(f"   ✓ E-E-A-T score: {audit_result['eeat']}/100")
        return audit_result

    def preview_article(self, article_data, audit_result):
        """Display article preview with audit results"""
        print("\n" + "="*60)
        print("ARTICLE PREVIEW")
        print("="*60)

        print(f"\n📌 TITLE: {article_data['title']}")
        print(f"\n📌 META:")
        print(f"   Title: {audit_result['meta_title']}")
        print(f"   Desc:  {audit_result['meta_desc']}")
        print(f"   Tags:  {', '.join(audit_result['tags'])}")

        print(f"\n📌 SEO SCORES:")
        print(f"   Overall: {audit_result['overall']}/100")
        print(f"   E-E-A-T: {audit_result['eeat']}/100")
        print(f"   Readability: {audit_result['readability']}/100")
        print(f"   Keyword Density: {audit_result['kd']}%")
        print(f"   Passive Voice: {audit_result['passive']}%")

        if audit_result['suggestions']:
            print(f"\n📌 SUGGESTIONS:")
            for s in audit_result['suggestions'][:3]:
                print(f"   • {s}")

        if audit_result['strengths']:
            print(f"\n📌 STRENGTHS:")
            for s in audit_result['strengths']:
                print(f"   ✓ {s}")

        print("\n" + "-"*60)
        print("CONTENT PREVIEW (first 800 chars):")
        print("-"*60)
        print(article_data['content'][:800] + "...")

    def publish_article(self, article_data):
        """Publish article to WordPress"""
        print(f"\n[3/4] Publishing to WordPress...")

        result = self.publisher.publish(article_data)

        if result['success']:
            print(f"   ✓ Published! URL: {result['url']}")
            print(f"   ✓ Post ID: {result['post_id']}")
        else:
            print(f"   ✗ Failed: {result.get('error', 'Unknown error')}")

        return result

    def save_locally(self, article_data, audit_result):
        """Save article as markdown file"""
        print(f"\n[4/4] Saving locally...")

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
            f.write(f"ai_generated: {self.use_ai}\n")
            f.write(f"seo_scores:\n")
            f.write(f"  overall: {audit_result['overall']}\n")
            f.write(f"  eeat: {audit_result['eeat']}\n")
            f.write(f"  readability: {audit_result['readability']}\n")
            f.write(f"  keyword_density: {audit_result['kd']}\n")
            f.write(f"  passive_voice: {audit_result['passive']}\n")
            f.write(f"generated_at: {datetime.now().isoformat()}\n")
            f.write(f"---\n\n")
            f.write(article_data['content'])

        print(f"   ✓ Saved to: {filepath}")
        return filepath


def main():
    print("="*60)
    print("  SYSTEM UPDATE INDIA - AUTO-BLOGGING SYSTEM")
    print("  AI-Powered Article Generation")
    print("="*60)

    system = BlogAutomationSystem()

    print("\n📝 ARTICLE DETAILS")
    print("-"*40)

    # Use command line args if provided
    if len(sys.argv) > 1:
        topic = sys.argv[1]
        category = sys.argv[2] if len(sys.argv) > 2 else "Tech Updates"
        keywords = sys.argv[3].split(',') if len(sys.argv) > 3 else []
        intent = sys.argv[4] if len(sys.argv) > 4 else "informational"
        context = sys.argv[5] if len(sys.argv) > 5 else ""
    else:
        topic = input("Topic (e.g., Windows 11 May 2026 Update): ").strip()
        if not topic:
            topic = "Windows 11 May 2026 Update"

        category = input("Category [Windows Updates]: ").strip() or "Windows Updates"

        keywords_input = input("Secondary keywords (comma-separated): ").strip()
        keywords = [k.strip() for k in keywords_input.split(',')] if keywords_input else []

        intent = input("Search intent (informational/howto/news/review) [informational]: ").strip().lower() or "informational"

        context = input("Extra context (version, bugs, etc.): ").strip()

    print("\n" + "="*60)
    print("Generating article...")
    print("="*60)

    try:
        article_data = system.generate_article(topic, category, keywords, intent, context)
        audit_result = system.audit_article(article_data)

        system.preview_article(article_data, audit_result)

        print("\n" + "="*60)
        print("OPTIONS")
        print("="*60)
        print("1. Publish to WordPress + Save locally")
        print("2. Save locally only")
        print("3. Preview again (full content)")
        print("4. Generate new article")
        print("5. Exit")

        choice = input("\nChoice (1-5): ").strip()

        if choice == '1':
            system.publish_article(article_data)
            system.save_locally(article_data, audit_result)
            print("\n🎉 Article published successfully!")
        elif choice == '2':
            system.save_locally(article_data, audit_result)
            print("\n✅ Article saved locally!")
        elif choice == '3':
            print("\n" + "="*60)
            print("FULL ARTICLE CONTENT:")
            print("="*60)
            print(article_data['content'])
        elif choice == '4':
            main()
        else:
            print("\nExited. Article data saved to memory.")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("If using AI, check your ANTHROPIC_API_KEY in .env file")


if __name__ == "__main__":
    main()