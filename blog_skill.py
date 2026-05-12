#!/usr/bin/env python3
"""
Blog Skill - Auto-blogging command line tool
Invoked as: python blog_skill.py [command] [args]
"""

import sys
import os
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from main import AutoBlogSystem


def run_blog_command(args):
    """Run a blog command"""

    if not args:
        show_help()
        return

    command = args[0].lower()
    system = AutoBlogSystem()

    if command == 'auto':
        # Full auto mode
        auto_publish = '--no-publish' not in args
        platforms = None

        for i, arg in enumerate(args):
            if arg == '--platforms' and i + 1 < len(args):
                platforms = args[i + 1].split(',')

        print("\n" + "=" * 60)
        print("  AUTO MODE: Research → Generate → Publish")
        print("=" * 60)

        system.auto_mode(platforms=platforms, limit=5, auto_publish=auto_publish)

    elif command == 'research':
        # Research only mode
        platforms = None

        for i, arg in enumerate(args):
            if arg == '--platforms' and i + 1 < len(args):
                platforms = args[i + 1].split(',')

        system.research_only(platforms=platforms, limit=5)

    elif command == 'topic':
        # Single topic mode
        if len(args) > 1:
            topic = ' '.join(args[1:])
            auto_publish = '--no-publish' not in args

            print("\n" + "=" * 60)
            print(f"  GENERATING: {topic}")
            print("=" * 60)

            system.generate_single(topic, auto_publish=auto_publish)
        else:
            print("Error: --topic requires a topic name")
            print("Example: python blog_skill.py topic 'Windows 11 Update'")

    elif command == 'generate':
        # Generate multiple topics
        count = int(args[1]) if len(args) > 1 and args[1].isdigit() else 5
        auto_publish = '--no-publish' not in args

        print("\n" + "=" * 60)
        print(f"  AUTO MODE: Generating {count} articles")
        print("=" * 60)

        system.auto_mode(limit=count, auto_publish=auto_publish)

    elif command == 'status':
        # Show system status
        print("\n" + "=" * 60)
        print("  SYSTEM STATUS")
        print("=" * 60)

        # Check if WordPress is configured
        from wordpress_publisher import WordPressPublisher
        import json

        with open('config.json', 'r') as f:
            config = json.load(f)

        publisher = WordPressPublisher(config['wordpress'])
        result = publisher.test_connection()

        if result['success']:
            print(f"\n  [OK] WordPress: Connected as {result['user']}")
        else:
            print(f"\n  [WARN] WordPress: {result['error']}")

        # Check AI
        print(f"\n  [OK] AI: OpenCode AI configured")
        print(f"  [OK] Model: {os.getenv('ANTHROPIC_MODEL', 'minimax-m2.5-free')}")

        # Check local files
        articles_dir = Path('articles')
        if articles_dir.exists():
            count = len(list(articles_dir.glob('*.md')))
            print(f"\n  [OK] Articles: {count} local backups")

    elif command == 'help':
        show_help()

    else:
        print(f"Unknown command: {command}")
        show_help()


def show_help():
    """Display help message"""
    print("""
SYSTEM UPDATE INDIA - BLOG SKILL

USAGE:
  python blog_skill.py <command> [options]

COMMANDS:
  auto              Research + Generate + Publish (fully automatic)
  research          Research only (show topics)
  topic <name>      Generate single article
  generate <n>      Generate N articles (default: 5)
  status            Show system status
  help              Show this help

OPTIONS:
  --platforms <list>  Comma-separated: windows,android,macos,ios,linux,chrome,firefox,office
  --no-publish        Save locally only (don't publish to WordPress)

EXAMPLES:
  python blog_skill.py auto
  python blog_skill.py auto --platforms windows,android
  python blog_skill.py research
  python blog_skill.py topic "Windows 11 May 2026 Update"
  python blog_skill.py generate 3
  python blog_skill.py status
""")


if __name__ == "__main__":
    run_blog_command(sys.argv[1:])