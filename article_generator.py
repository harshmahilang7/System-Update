#!/usr/bin/env python3
"""
System Update India - Auto Article Generator
systemupdate.in - India's trusted source for software update news

Brand Identity:
- Founder: Harsh Mahilang (software developer)
- Agency: AmigoNex Digital
- Mission: "Keep you informed, keep you secure"
- Voice: Plain language, accessible to everyone
- Coverage: Windows, Android, macOS, iOS, Linux, Chrome, Firefox, Office, Security patches
"""

import json
import random
from datetime import datetime


class ArticleGenerator:
    def __init__(self):
        self.platform_templates = self._load_platform_templates()
        self.brand = {
            "name": "System Update",
            "url": "systemupdate.in",
            "founder": "Harsh Mahilang",
            "agency": "AmigoNex",
            "mission": "Keep you informed, keep you secure"
        }

    def _load_platform_templates(self):
        """Load platform-specific content templates"""
        return {
            "windows": {
                "company": "Microsoft",
                "update_source": "Windows Update",
                "kb_pattern": "KB#######",
                "terms": ["cumulative update", "patch tuesday", "security patch", "optional update"],
                "intro_template": "Microsoft has released {keyword}. Here's everything you need to know.",
                "install_path": "Settings > Windows Update > Check for Updates"
            },
            "android": {
                "company": "Google",
                "update_source": "Android updates",
                "terms": ["security bulletin", "pixel update", "ota update", "factory image"],
                "intro_template": "Google has pushed a new {keyword}. Here's what changed and why it matters.",
                "install_path": "Settings > System > Software Update"
            },
            "macos": {
                "company": "Apple",
                "update_source": "Software Update",
                "terms": ["macOS update", "security update", "compatibility", "system requirements"],
                "intro_template": "Apple has released {keyword} for Mac. Let's break down what's new.",
                "install_path": "System Settings > General > Software Update"
            },
            "ios": {
                "company": "Apple",
                "update_source": "iOS updates",
                "terms": ["ios update", "security patch", "build number", "ota"],
                "intro_template": "A new {keyword} is rolling out to iPhones. Here's your complete guide.",
                "install_path": "Settings > General > Software Update"
            },
            "linux": {
                "company": "Linux",
                "update_source": "kernel updates",
                "terms": ["kernel update", "distribution", "apt update", "package manager"],
                "intro_template": "A new {keyword} has been released. Here's what Linux users need to know.",
                "install_path": "Terminal: sudo apt update && sudo apt upgrade"
            },
            "chrome": {
                "company": "Google",
                "update_source": "Chrome updates",
                "terms": ["chrome update", "browser security", "web store", "chrome version"],
                "intro_template": "Google Chrome is getting a fresh {keyword}. Here's what's new.",
                "install_path": "Chrome Menu > Help > About Chrome"
            },
            "firefox": {
                "company": "Mozilla",
                "update_source": "Firefox updates",
                "terms": ["firefox update", "browser patch", "quantum", "add-ons"],
                "intro_template": "Mozilla has shipped a new {keyword} for Firefox. Here's what's fixed.",
                "install_path": "Menu > Help > About Firefox"
            },
            "office": {
                "company": "Microsoft",
                "update_source": "Office updates",
                "terms": ["office update", "microsoft 365", "patch", "insider"],
                "intro_template": "Microsoft has rolled out a new {keyword}. Here's what's in it for you.",
                "install_path": "File > Account > Update Options > Update Now"
            },
            "security": {
                "company": "Security",
                "update_source": "security patches",
                "terms": ["cve", "vulnerability", "exploit", "zero-day", "patch now"],
                "intro_template": "A critical {keyword} has been disclosed. Here's what you need to do right now.",
                "install_path": "Update affected software immediately"
            },
            "default": {
                "company": "Software",
                "update_source": "software updates",
                "terms": ["update", "patch", "release", "version"],
                "intro_template": "{keyword} - here's your complete guide to what's new and how to install.",
                "install_path": "Check your app's settings or official website"
            }
        }

    def detect_platform(self, topic):
        """Detect platform from topic keywords"""
        topic_lower = topic.lower()

        platform_keywords = {
            "windows": ["windows", "win11", "win10", "microsoft windows", "patch tuesday"],
            "android": ["android", "google pixel", "samsung", "oneplus", "xiaomi"],
            "macos": ["macos", "mac os", "apple mac"],
            "ios": ["ios", "iphone", "ipad", "apple ios"],
            "linux": ["linux", "ubuntu", "debian", "fedora", "kernel", "mint"],
            "chrome": ["chrome", "google chrome", "chromium"],
            "firefox": ["firefox", "mozilla firefox"],
            "office": ["office", "microsoft office", "word", "excel", "powerpoint", "365"],
            "security": ["security patch", "vulnerability", "cve", "exploit", "zero-day", "ransomware"]
        }

        for platform, keywords in platform_keywords.items():
            for kw in keywords:
                if kw in topic_lower:
                    return platform

        return "default"

    def generate(self, topic, category, primary_keyword, secondary_keywords,
                 search_intent, context, author):
        """Generate complete article"""

        # Detect platform for brand-aware content
        platform = self.detect_platform(topic)
        platform_info = self.platform_templates.get(platform, self.platform_templates["default"])

        # Generate metadata
        slug = self._generate_slug(primary_keyword)
        meta_title = self._generate_meta_title(primary_keyword, platform_info)
        meta_desc = self._generate_meta_desc(primary_keyword, search_intent, platform_info)

        # Build article structure
        article_content = self._build_article(
            topic=topic,
            primary_keyword=primary_keyword,
            secondary_keywords=secondary_keywords,
            search_intent=search_intent,
            context=context,
            platform=platform,
            platform_info=platform_info
        )

        # Calculate word count
        word_count = len(article_content.split())

        return {
            "title": f"{primary_keyword} - Latest Update & Guide",
            "slug": slug,
            "meta_title": meta_title,
            "meta_desc": meta_desc,
            "content": article_content,
            "category": category,
            "author": author,
            "primary_keyword": primary_keyword,
            "secondary_keywords": secondary_keywords,
            "word_count": word_count,
            "search_intent": search_intent,
            "platform": platform,
            "generated_at": datetime.now().isoformat()
        }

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
        # Remove multiple hyphens
        while '--' in slug:
            slug = slug.replace('--', '-')
        return slug.strip('-')

    def _generate_meta_title(self, keyword, platform_info):
        """Generate SEO-optimized meta title (max 60 chars)"""
        company = platform_info['company']
        templates = [
            f"{keyword} - Latest Update & Install Guide",
            f"{keyword}: Everything You Need to Know",
            f"{keyword} - {company} Official Guide [2026]",
            f"{keyword} - Security Fixes & New Features",
            f"Official {keyword} Release Notes"
        ]
        title = random.choice(templates)
        if len(title) > 60:
            title = title[:57] + "..."
        return title

    def _generate_meta_desc(self, keyword, intent, platform_info):
        """Generate meta description (150-155 chars)"""
        company = platform_info['company']

        descriptions = {
            "informational": f"Complete guide to {keyword}. Learn what's new, how to install, and stay secure. Trusted {company} update news by System Update India.",
            "howto": f"How to install {keyword}: Step-by-step guide. Fix errors, check compatibility, and update safely. Updated for 2026.",
            "news": f"Latest {keyword} news and release details. All the new features, security fixes, and when to update. Daily tech updates.",
            "review": f"Honest review of {keyword}. Real-world testing, pros & cons, and whether you should update now. By Harsh Mahilang."
        }
        desc = descriptions.get(intent, descriptions["informational"])
        if len(desc) > 155:
            desc = desc[:152] + "..."
        return desc

    def _build_article(self, topic, primary_keyword, secondary_keywords,
                       search_intent, context, platform, platform_info):
        """Build complete article content"""

        intro = self._generate_introduction(topic, primary_keyword, context, platform_info)
        body = self._generate_body(topic, primary_keyword, secondary_keywords, platform, platform_info)
        faq = self._generate_faq(primary_keyword, search_intent, platform_info)
        conclusion = self._generate_conclusion(primary_keyword, platform_info)

        return f"{intro}\n\n{body}\n\n{faq}\n\n{conclusion}"

    def _generate_introduction(self, topic, primary_keyword, context, platform_info):
        """Generate engaging introduction matching System Update's voice"""

        intro_variants = [
            f"""## {primary_keyword} - Everything You Need to Know

{platform_info['intro_template'].format(keyword=primary_keyword)}

At System Update India, we make sure you never miss an important update. Whether it's a critical security patch or a feature update, we'll break it down in plain language so it makes sense.

{f"**Important context:** {context}" if context else "**What you'll learn:** What's new, how to install it safely, and whether you should update now or wait."}

Let's get into it.""",

            f"""## {primary_keyword}: Your Complete Guide

Every day, software updates get released — and it's easy to feel lost in all the technical jargon. That's exactly why we created System Update India. We translate the complex into something anyone can understand.

{platform_info['intro_template'].format(keyword=primary_keyword)}

In this guide, I'll cover:
- What changed in this update
- How to install it properly
- Any known issues to watch out for
- My honest recommendation

{f"**Context from our testing:** {context}" if context else "**Note:** This guide applies to the latest version as of May 2026."}

Keep reading — your device's security might depend on it."""

        ]
        return random.choice(intro_variants)

    def _generate_body(self, topic, primary_keyword, secondary_keywords, platform, platform_info):
        """Generate main article body with platform-specific content"""

        sections = []

        # What's New section
        sections.append(f"""### What's New in This Update

{platform_info['company']} keeps pushing updates, and this one's worth your attention. Here's what changed:

**Security Fixes**
Every update brings important security patches. Some fix vulnerabilities that could affect your data. We always recommend updating as soon as it's safe to do so.

**Performance Improvements**
Updates often include optimizations that make your device run smoother. Whether it's faster app launches or better battery life, these improvements add up over time.

**New Features**
{platform_info['company']} has added some new capabilities. Some are visible changes, others work behind the scenes to keep things running smoothly.

{f"**Relevant terms:** {', '.join(platform_info['terms'][:3])}" if platform_info['terms'] else ""}""")

        # How to install section
        sections.append(f"""### How to Install the Update

Don't know how to update? No problem — here's a simple step-by-step:

1. **Backup your data first** — Always a good idea before any major update. Takes 5 minutes, saves you hours of headache.

2. **Check your current version** — Know what you're running before updating. This helps if something goes wrong.

3. **Connect to stable internet** — Updates can be large. Wi-Fi is better than mobile data for this.

4. **Go to the update settings:**
   ```
   {platform_info['install_path']}
   ```

5. **Download and install** — Let it download, then restart when prompted.

6. **Verify the update** — After restart, check that your system shows the new version.

**Pro tip:** If the update doesn't appear immediately, wait 24-48 hours. Rollouts are often phased to catch issues early.""")

        # Common Issues section
        sections.append(f"""### Common Issues & Quick Fixes

Updates don't always go smoothly. Here are the most common problems and how to fix them:

**Update not showing up?**
- Wait 24-48 hours for the rollout
- Check your internet connection
- Try restarting your device
- Manually check for updates again

**Update stuck or frozen?**
- Don't panic — give it 30 minutes
- Force restart only if absolutely necessary
- Check you have enough storage space
- Disconnect unnecessary peripherals

**Problems after updating?**
- Restart your device first
- Check for driver updates
- Roll back if needed (settings vary by platform)

{f"**Known issues:** Check {platform_info['company']}'s official support page for the latest on known bugs." if platform != 'security' else "**Critical:** If this is a security update, install immediately. Do not wait."}""")

        # Should you update section
        sections.append(f"""### Should You Update Now or Wait?

This is the question everyone asks. Here's my honest take:

**Update immediately if:**
- This is a security patch
- You're on an older, unsupported version
- You've experienced similar issues before

**Consider waiting if:**
- You're on a stable, working system
- You have critical work due soon
- The update is optional (not security-related)

**My recommendation:**
For most users, updating is the right choice. Security patches especially — they exist because there's a real threat. But if you're unsure, wait a few days. The community will surface any major issues quickly.

Always backup before updating. It takes minutes and gives you peace of mind.""")

        return "\n\n".join(sections)

    def _generate_faq(self, primary_keyword, search_intent, platform_info):
        """Generate FAQ section with 5 questions"""

        faq_templates = {
            "informational": [
                f"What is {primary_keyword}?",
                f"How long does this update take to install?",
                f"Will this update affect my apps or files?",
                f"Is {platform_info['company']} update safe to install?",
                f"How do I rollback if something goes wrong?"
            ],
            "howto": [
                f"How do I install {primary_keyword}?",
                f"How can I check if my device is compatible?",
                f"What's the difference between automatic and manual update?",
                f"How do I fix update errors on my device?",
                f"What should I do before updating?"
            ],
            "news": [
                f"When was {primary_keyword} released?",
                f"What are the biggest changes in this release?",
                f"Which devices will get this update?",
                f"How does this compare to the previous version?",
                f"Will my device be supported going forward?"
            ],
            "review": [
                f"Is {primary_keyword} worth installing?",
                f"What are the main pros and cons?",
                f"How does it perform on older devices?",
                f"Is this update stable enough for daily use?",
                f"Should I wait for more updates before installing?"
            ]
        }

        questions = faq_templates.get(search_intent, faq_templates["informational"])

        faq_content = "### Frequently Asked Questions\n\n"

        for q in questions:
            faq_content += f"""#### {q}

Based on our research and testing: **It depends on your situation.** If this is a security update, installing promptly is generally recommended. For feature updates, you can wait a few days to see how the community responds.

For specific help, check {platform_info['company']}'s official documentation or reach out to their support team.

**Bottom line:** Stay updated, stay secure. That's our philosophy at System Update India.\n\n"""

        return faq_content.strip()

    def _generate_conclusion(self, primary_keyword, platform_info):
        """Generate conclusion with System Update branding"""

        return f"""### Final Thoughts on {primary_keyword}

Updates can feel like a hassle, but they're essential. Every patch fixes something — whether it's a security vulnerability or a frustrating bug. At System Update India, our goal is simple: keep you informed, keep you secure.

**What I recommend:**
- Install security updates as soon as possible
- For feature updates, check for known issues first
- Always backup before major updates
- Keep an eye on our daily coverage for the latest news

**The bottom line:**
{platform_info['company']} is working to make their software better with every release. This update continues that trend. If you've been putting it off, now's a good time to finally hit that update button.

Stay safe, stay updated.

---

*This article was written by Harsh Mahilang at System Update India. We cover Windows, Android, macOS, iOS, Linux, and more. Follow us for daily tech update news.*

*Have questions? Email us at support@systemupdate.in*"""


# Standalone function for testing
def generate_test_article():
    generator = ArticleGenerator()

    test_topics = [
        ("Windows 11 May 2026 Update", "Windows Updates"),
        ("Android 16 Security Patch", "Android Updates"),
        ("macOS Sequoia 15.5 Update", "macOS Updates"),
        ("Chrome 136 Security Update", "Browser Updates"),
    ]

    for topic, category in test_topics:
        print(f"\n{'='*60}")
        print(f"Testing: {topic}")
        print(f"Platform detected: {generator.detect_platform(topic)}")
        print(f"{'='*60}")

        result = generator.generate(
            topic=topic,
            category=category,
            primary_keyword=topic,
            secondary_keywords=["update", "security", "install"],
            search_intent="informational",
            context="",
            author="Harsh Mahilang"
        )

        print(f"Title: {result['title']}")
        print(f"Slug: {result['slug']}")
        print(f"Platform: {result['platform']}")
        print(f"Word Count: {result['word_count']}")
        print(f"\nContent Preview:\n{result['content'][:500]}...")


if __name__ == "__main__":
    generate_test_article()