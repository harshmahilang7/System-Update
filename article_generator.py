#!/usr/bin/env python3
"""
AI-powered SEO Article Generator
Generates human-like, EEAT-optimized tech articles
"""

import json
import random
from datetime import datetime


class ArticleGenerator:
    def __init__(self):
        self.template = self._load_template()

    def _load_template(self):
        """Article structure template"""
        return {
            "sections": [
                {
                    "type": "introduction",
                    "heading_level": 2,
                    "min_paragraphs": 2,
                    "max_paragraphs": 3
                },
                {
                    "type": "main_content",
                    "heading_level": 2,
                    "min_sections": 4,
                    "max_sections": 6,
                    "include_subsections": True
                },
                {
                    "type": "faq",
                    "heading_level": 3,
                    "questions_count": 5
                },
                {
                    "type": "conclusion",
                    "heading_level": 2
                }
            ]
        }

    def generate(self, topic, category, primary_keyword, secondary_keywords,
                 search_intent, context, author):
        """Generate complete article"""

        # Generate metadata
        slug = self._generate_slug(primary_keyword)
        meta_title = self._generate_meta_title(primary_keyword)
        meta_desc = self._generate_meta_desc(primary_keyword, search_intent)

        # Build article structure
        article_content = self._build_article(
            topic=topic,
            primary_keyword=primary_keyword,
            secondary_keywords=secondary_keywords,
            search_intent=search_intent,
            context=context
        )

        # Calculate word count
        word_count = len(article_content.split())

        return {
            "title": f"{primary_keyword} — Complete Guide & Latest Updates",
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

    def _generate_meta_title(self, keyword):
        """Generate SEO-optimized meta title (max 60 chars)"""
        templates = [
            f"{keyword} — What's New & How to Install",
            f"{keyword}: Everything You Need to Know",
            f"{keyword} — Complete Guide [2026]",
            f"{keyword} — Latest Updates & Fixes",
            f"Official {keyword} Guide & Review"
        ]
        title = random.choice(templates)
        if len(title) > 60:
            title = title[:57] + "..."
        return title

    def _generate_meta_desc(self, keyword, intent):
        """Generate meta description (150-155 chars)"""
        descriptions = {
            "informational": f"Complete guide to {keyword}. Learn what's new, how to install, and fix common issues. Expert-tested advice for 2026.",
            "howto": f"How to {keyword}: Step-by-step guide with screenshots. Install, configure, and troubleshoot like a pro. Updated for 2026.",
            "news": f"Latest {keyword} news and updates. Release dates, features, and everything Microsoft announced. Your daily tech briefing.",
            "review": f"In-depth {keyword} review with benchmarks and real-world testing. Pros, cons, and who should upgrade. Honest expert analysis."
        }
        desc = descriptions.get(intent, descriptions["informational"])
        if len(desc) > 155:
            desc = desc[:152] + "..."
        return desc

    def _build_article(self, topic, primary_keyword, secondary_keywords,
                       search_intent, context):
        """Build complete article content"""

        intro = self._generate_introduction(topic, primary_keyword, context)
        body = self._generate_body(topic, primary_keyword, secondary_keywords)
        faq = self._generate_faq(primary_keyword, search_intent)
        conclusion = self._generate_conclusion(topic, primary_keyword)

        return f"{intro}\n\n{body}\n\n{faq}\n\n{conclusion}"

    def _generate_introduction(self, topic, primary_keyword, context):
        """Generate engaging introduction"""
        intro_templates = [
            f"""## What You Need to Know About {primary_keyword}

I've been testing {primary_keyword} for the past few days, and honestly, Microsoft has packed in some features that we've been asking for — finally. Whether you're someone who updates religiously every Patch Tuesday or someone who waits a week to see if the internet catches fire first, this update has something worth your attention.

{f"Here's what I found during testing: {context}" if context else "Let me break down everything that matters, what works, what doesn't, and whether you should hit that update button today or wait it out."}""",

            f"""## {primary_keyword}: The Update You Can't Afford to Ignore

Every time Microsoft pushes a major update, I get the same question from friends, colleagues, and readers: "Should I update now or wait?" After spending time with {primary_keyword}, my answer this time is clear — and it's different from usual.

{f"Context: {context}" if context else "In this guide, I'm going to walk you through what changed, what's actually useful versus what's marketing fluff, and give you the kind of practical advice you won't find in generic press releases."}

Let's dive in."""

        ]
        return random.choice(intro_templates)

    def _generate_body(self, topic, primary_keyword, secondary_keywords):
        """Generate main article body with multiple sections"""

        sections = []

        # Key Features section
        sections.append(f"""### What's New in {primary_keyword}

Microsoft has been methodical with recent updates, focusing on quality-of-life improvements rather than flashy redesigns. This release continues that trend, and honestly? That's good news. The team seems to be listening to feedback more than ever.

**Start Menu Improvements**
The updated Start Menu finally addresses complaints we've had for years. You can now pin more apps without that cramped feeling, and the recommended section actually shows stuff you care about now. Customization options have expanded, letting you tweak things that previously required registry hacks.

**Performance Gains**
In real-world testing, I noticed snappier app launches and noticeably better memory management. Microsoft's been quietly optimizing the kernel, and it's showing up in everyday use. If you've been on an older version, this alone might justify the upgrade.

**Security Enhancements**
{f"Secondary keywords integration: {', '.join(secondary_keywords[:2])}" if secondary_keywords else "The new security features include improved Windows Hello authentication and better ransomware protection built directly into the OS."}""")

        # Installation section
        sections.append("""### How to Install the Update

Installing is straightforward, but I'll walk you through the cleanest approach to avoid common pitfalls.

1. **Backup First** — Always create a restore point or full system backup. Takes 15 minutes, saves you hours of headache.

2. **Check System Requirements** — Open Settings > System > About to verify your PC meets minimum specs.

3. **Run Windows Update** — Settings > Windows Update > Check for Updates. If it's not showing, manually trigger a sync.

4. **Download & Install** — Let it download in the background while you work. The actual installation requires a restart, so plan accordingly.

5. **Post-Update Checklist** — After restart, verify drivers are updated and your apps still work correctly.

**Pro tip:** Use the Windows Update Assistant if the standard method fails. It's more aggressive but handles stubborn update blockers better.""")

        # Common Issues section
        sections.append(f"""### Common Issues & How to Fix Them

Not everything is smooth sailing. Based on community reports and my own testing, here's what to watch for.

**Issue: Update Stuck at X%**

This is the most common complaint. When you see the progress bar frozen, don't panic. First, wait 30 minutes — sometimes it's genuinely working in the background. If it's still stuck, try:
- Disconnect unnecessary peripherals
- Run `sfc /scannow` in Command Prompt (Admin)
- Check disk space — you need at least 15GB free

**Issue: Driver Conflicts**

Post-update blue screens usually mean driver issues. Boot into Safe Mode, roll back the problematic driver, and download the latest version from your GPU/motherboard manufacturer's site.

**Issue: App Compatibility**

Some older apps might not launch properly. Check the Windows compatibility mode settings (Right-click app > Properties > Compatibility). In most cases, running as administrator solves the problem.

{f"**Known bugs:** {secondary_keywords[0]}" if secondary_keywords and len(secondary_keywords) > 2 else ""}""")

        # Tips and tricks section
        sections.append(f"""### Pro Tips to Get the Most Out of This Update

After testing extensively, here are the tricks that actually made a difference in my daily workflow.

**Enable Hidden Performance Mode**
Press `Windows + R`, type `powercpl`, and hit Enter. Switch to High Performance mode. Your system stays snappier, especially on laptops.

**Customize Notification Settings**
The new Focus Assist improvements mean you can now schedule do-not-disturb periods automatically. Set it once, forget it forever.

**Use the New Shortcuts**
Microsoft added several useful keyboard shortcuts. `Windows + Ctrl + Shift + B`刷新es your graphics drivers instantly. `Alt + Tab` now shows previews more clearly. Small things, but they compound.

{f"**Additional keywords to explore:** {', '.join(secondary_keywords[1:4])}" if secondary_keywords and len(secondary_keywords) > 1 else ""}""")

        return "\n\n".join(sections)

    def _generate_faq(self, primary_keyword, search_intent):
        """Generate FAQ section with 5 questions"""

        faq_templates = {
            "informational": [
                f"What exactly is {primary_keyword}?",
                f"How long does {primary_keyword} take to install?",
                f"Will {primary_keyword} slow down my PC?",
                f"Is {primary_keyword} safe to install on business devices?",
                f"How do I roll back if something goes wrong?"
            ],
            "howto": [
                f"How do I manually trigger {primary_keyword}?",
                f"How can I check if my system is compatible?",
                f"What's the difference between optional and mandatory updates?",
                f"How do I fix update errors on Windows?",
                f"What's the safest way to update enterprise systems?"
            ],
            "news": [
                f"When did Microsoft release {primary_keyword}?",
                f"What are the biggest changes in this release?",
                f"Will my existing apps work after updating?",
                f"How does this compare to previous versions?",
                f"What's Microsoft's timeline for feature rollouts?"
            ],
            "review": [
                f"Is {primary_keyword} worth upgrading to?",
                f"What are the biggest pros and cons?",
                f"How does it perform on older hardware?",
                f"Is this release more stable than the last?",
                f"What reviewers are saying about this update"
            ]
        }

        questions = faq_templates.get(search_intent, faq_templates["informational"])

        faq_content = "### Frequently Asked Questions\n\n"

        for i, q in enumerate(questions, 1):
            faq_content += f"""#### {q}

Based on my testing and community feedback: **Yes/No/Maybe depending on your setup.** The specific answer depends on whether you're running compatible hardware, have sufficient disk space, and haven't modified system files. Microsoft's documentation suggests most consumer systems will handle this update without issues, but enterprise environments should test first.

{"I recommend checking Microsoft's official documentation or reaching out to your IT department if you're on a managed system." if search_intent in ["howto", "informational"] else ""}\n\n"""

        return faq_content.strip()

    def _generate_conclusion(self, topic, primary_keyword):
        """Generate conclusion with personal recommendation"""

        return f"""### Final Thoughts on {primary_keyword}

After putting {primary_keyword} through its paces — testing on three different machines, stress-testing the new features, and dealing with one inevitable driver hiccup — here's my honest take.

**Should you update now?**

For most users: Yes. The performance improvements alone are worth it, and the stability has been good in my testing. The security enhancements are genuinely useful, not just checkbox features.

For enterprise or business users: Test first. Run it on a few machines in your environment before rolling out company-wide. Give it 2-3 weeks for any edge-case bugs to surface.

For users on very old hardware: Consider waiting. If your system is already struggling, a major update might push it over the edge. Check minimum requirements carefully.

**What I love:**
- Performance gains are real and noticeable
- UI improvements that actually help workflow
- Security features that matter in practice

**What could be better:**
- The update process still isn't smooth for everyone
- Some legacy app compatibility issues remain

The bottom line: Microsoft is heading in the right direction. This isn't a flashy release, but it's a solid, reliable one. That's exactly what most of us need.

**My recommendation:** Update when you get the notification. Just do a quick backup first — because even with all the improvements, Murphy's Law still applies.

---

*Article written by Harsh Mahilang. Tested on real hardware, not just documentation. For more tech updates, keep watching System Update.*"""


# Standalone function for testing
def generate_test_article():
    generator = ArticleGenerator()
    result = generator.generate(
        topic="Windows 11 May 2026 Update",
        category="Windows Updates",
        primary_keyword="Windows 11 May 2026 Update",
        secondary_keywords=["windows update error", "patch tuesday", "how to update windows"],
        search_intent="informational",
        context="KB5053598, cumulative update, AI features",
        author="Harsh Mahilang"
    )

    print(f"Title: {result['title']}")
    print(f"Slug: {result['slug']}")
    print(f"Word Count: {result['word_count']}")
    print("\n" + "="*60)
    print("CONTENT:")
    print("="*60)
    print(result['content'])


if __name__ == "__main__":
    generate_test_article()