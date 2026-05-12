#!/usr/bin/env python3
"""
Blog Skill - Auto-blogging command line tool
Can be invoked as a skill or standalone script
"""

import sys
import os
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from main import BlogAutomationSystem


def run_blog_skill(topic=None, category=None, keywords=None, intent=None, context=None):
    """Run the blog automation system with optional parameters"""
    print("="*60)
    print("  SYSTEM UPDATE AUTO-BLOGGING SYSTEM")
    print("  India's Daily Tech Update Blog")
    print("="*60)

    system = BlogAutomationSystem()

    # Use provided parameters or ask interactively
    if not topic:
        topic = input("\nTopic (e.g., Windows 11 May 2026 Update): ").strip()
        if not topic:
            topic = "Windows 11 May 2026 Update"

    if not category:
        category = input("Category [Windows Updates]: ").strip() or "Windows Updates"

    if not keywords:
        keywords_input = input("Secondary keywords (comma-separated): ").strip()
        keywords = [k.strip() for k in keywords_input.split(',')] if keywords_input else []

    if not intent:
        intent = input("Search intent (informational/howto/news/review) [informational]: ").strip().lower() or "informational"

    if not context:
        context = input("Extra context (version, bugs, etc.): ").strip()

    print("\n" + "="*60)
    print("Generating article...")
    print("="*60)

    article_data = system.generate_article(topic, category, keywords, intent, context)
    audit_result = system.audit_article(article_data)

    system.preview_article(article_data, audit_result)

    return article_data, audit_result


if __name__ == "__main__":
    # Parse command line arguments
    args = sys.argv[1:]

    topic = None
    category = None
    keywords = None
    intent = None
    context = None

    i = 0
    while i < len(args):
        if args[i] == '--topic' and i + 1 < len(args):
            topic = args[i + 1]
            i += 2
        elif args[i] == '--category' and i + 1 < len(args):
            category = args[i + 1]
            i += 2
        elif args[i] == '--keywords' and i + 1 < len(args):
            keywords = [k.strip() for k in args[i + 1].split(',')]
            i += 2
        elif args[i] == '--intent' and i + 1 < len(args):
            intent = args[i + 1]
            i += 2
        elif args[i] == '--context' and i + 1 < len(args):
            context = args[i + 1]
            i += 2
        else:
            i += 1

    run_blog_skill(topic, category, keywords, intent, context)