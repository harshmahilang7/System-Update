#!/usr/bin/env python3
"""
AI Image Generator for System Update India
Generates 3-5 SEO-optimized images per article
Uses Higherfield/Midjourney style for quality
"""

import os
import requests
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict


class SEImageGenerator:
    """SEO-optimized image generator for blog posts"""

    def __init__(self):
        self.api_key = os.getenv("ANTHROPIC_API_KEY") or "sk-bChZN8CO81I6I4VP9BiEGjhoK3wAEd8tsbsBtH4cuGV3F6NVh4dLIw3HifZnHKR2"
        self.base_url = os.getenv("ANTHROPIC_BASE_URL") or "https://opencode.ai/zen"
        self.model = os.getenv("ANTHROPIC_MODEL") or "minimax-m2.5-free"

        # Image types needed for each blog post
        self.image_types = [
            {"name": "featured", "purpose": "Featured image for post", "size": "1200x675", "ratio": "16:9"},
            {"name": "intro", "purpose": "Introduction section image", "size": "800x600", "ratio": "4:3"},
            {"name": "feature_1", "purpose": "Feature highlight image 1", "size": "800x600", "ratio": "4:3"},
            {"name": "feature_2", "purpose": "Feature highlight image 2", "size": "800x600", "ratio": "4:3"},
            {"name": "conclusion", "purpose": "Conclusion section image", "size": "800x600", "ratio": "4:3"},
        ]

        # Platform-specific styles
        self.platform_styles = {
            "windows": {
                "theme": "Windows 11 design language, Fluent Design",
                "colors": "Blue and purple gradient, modern Microsoft aesthetics",
                "elements": "Windows logo, taskbar, Start menu, desktop"
            },
            "android": {
                "theme": "Material Design 3, modern Android UI",
                "colors": "Green, teal, clean Google design",
                "elements": "Android robot, app icons, notification shade"
            },
            "ios": {
                "theme": "Apple Human Interface Guidelines, sleek iOS design",
                "colors": "Silver, white, minimal Apple aesthetics",
                "elements": "iPhone, iOS icons, Control Center"
            },
            "macos": {
                "theme": "macOS Sonoma design, glass morphism",
                "colors": "Blue gradient, Apple desktop",
                "elements": "MacBook, desktop widgets, Stage Manager"
            },
            "linux": {
                "theme": "Modern Linux desktop environments",
                "colors": "Various distro colors, dark mode",
                "elements": "Tux penguin, terminal, desktop environment"
            },
            "chrome": {
                "theme": "Clean web browser interface",
                "colors": "Google colors, white backgrounds",
                "elements": "Chrome logo, tabs, address bar"
            },
            "firefox": {
                "theme": "Mozilla Firefox design",
                "colors": "Fox orange, modern browser",
                "elements": "Firefox logo, Quantum design elements"
            },
            "office": {
                "theme": "Microsoft 365 Fluent design",
                "colors": "Colorful Office icons, modern productivity",
                "elements": "Word, Excel, PowerPoint icons, Microsoft 365"
            },
            "security": {
                "theme": "Cybersecurity and protection",
                "colors": "Green shield, secure blue",
                "elements": "Lock, shield, firewall, protection icons"
            }
        }

    def generate_post_images(self, topic: str, platform: str = "default", count: int = 4) -> List[Dict]:
        """
        Generate multiple SEO-optimized images for a blog post
        Minimum 3, maximum 5 images per post

        Args:
            topic: Article topic
            platform: Platform for styling
            count: Number of images (3-5)

        Returns:
            List of image dictionaries with all SEO metadata
        """
        print(f"  [IMAGES] Generating {count} SEO-optimized images...")

        # Clamp count to valid range
        count = max(3, min(5, count))

        # Get platform style
        style = self.platform_styles.get(platform, self.platform_styles.get("windows"))

        # Select image types
        selected_types = self.image_types[:count]

        images = []
        for img_type in selected_types:
            img_data = self._generate_single_image(
                topic=topic,
                img_type=img_type,
                style=style,
                platform=platform
            )
            if img_data:
                images.append(img_data)

        print(f"  [IMAGES] Generated {len(images)} images")
        return images

    def _generate_single_image(self, topic: str, img_type: Dict, style: Dict, platform: str) -> Optional[Dict]:
        """Generate a single SEO-optimized image"""

        img_name = img_type["name"]

        # Build image prompt for Higherfield quality
        prompt = self._build_higherfield_prompt(topic, img_type, style)

        # Generate image (using placeholder for now - would call AI API)
        result = self._generate_with_ai(prompt, topic, img_name)

        if result:
            # Add SEO metadata
            result["alt_text"] = self._generate_alt_text(topic, img_name, platform)
            result["caption"] = self._generate_caption(topic, img_name)
            result["description"] = self._generate_description(topic, img_name)
            result["img_type"] = img_name
            result["platform"] = platform

        return result

    def _build_higherfield_prompt(self, topic: str, img_type: Dict, style: Dict) -> str:
        """Build Higherfield/Midjourney quality prompt"""

        prompt = f"""
Create a high-quality featured image for a tech blog article.

Topic: {topic}
Image Type: {img_type['purpose']}
Dimensions: {img_type['size']} pixels ({img_type['ratio']})

Style Requirements:
- Theme: {style['theme']}
- Colors: {style['colors']}
- Design Elements: {style['elements']}

Quality Standards:
- Higherfield/Midjourney V6 quality
- Professional tech blog photography
- Clean, modern composition
- High resolution, sharp focus
- Natural lighting
- No text overlay
- No watermarks
- Copyright-free
- 4K quality

The image should be visually striking and relevant to the topic.
"""

        return prompt.strip()

    def _generate_with_ai(self, prompt: str, topic: str, img_name: str) -> Optional[Dict]:
        """Generate image using AI API"""

        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            payload = {
                "model": "minimax-image-01",
                "prompt": prompt,
                "num_images": 1,
                "size": "1024x1024"
            }

            response = requests.post(
                f"{self.base_url}/v1/images/generations",
                headers=headers,
                json=payload,
                timeout=60
            )

            if response.status_code == 200:
                result = response.json()

                if "data" in result and len(result["data"]) > 0:
                    image_url = result["data"][0].get("url", "")

                    # Save locally
                    return self._save_image(image_url, topic, img_name)

            return None

        except Exception as e:
            print(f"  [IMAGE] AI generation error: {str(e)[:50]}")
            return None

    def _save_image(self, image_url: str, topic: str, img_name: str) -> Dict:
        """Download and save image locally"""

        try:
            response = requests.get(image_url, timeout=30)
            response.raise_for_status()

            # Create images directory
            images_dir = Path("images")
            images_dir.mkdir(exist_ok=True)

            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            slug = self._slugify(topic)
            filename = f"{timestamp}_{slug}_{img_name}.png"
            filepath = images_dir / filename

            # Save image
            with open(filepath, 'wb') as f:
                f.write(response.content)

            return {
                "path": str(filepath),
                "url": image_url,
                "filename": filename,
                "size": len(response.content)
            }

        except Exception as e:
            print(f"  [IMAGE] Save error: {str(e)[:50]}")
            return None

    def _slugify(self, text: str) -> str:
        """Convert text to slug"""
        import re
        text = text.lower()
        text = re.sub(r'[^\w\s-]', '', text)
        text = re.sub(r'[-\s]+', '-', text)
        return text[:50]

    def _generate_alt_text(self, topic: str, img_type: str, platform: str) -> str:
        """Generate SEO-optimized alt text (max 125 chars)"""
        alt_texts = {
            "featured": f"{topic} - System Update India featured image",
            "intro": f"Illustration showing {topic} overview and introduction",
            "feature_1": f"Screenshot highlighting {topic} new features",
            "feature_2": f"Technical view of {topic} functionality",
            "feature_3": f"Details of {topic} update components",
            "conclusion": f"Summary visual for {topic} - System Update India"
        }

        alt = alt_texts.get(img_type, f"{topic} - {platform} update")
        return alt[:125]

    def _generate_caption(self, topic: str, img_type: str) -> str:
        """Generate image caption"""
        captions = {
            "featured": f"Featured image for {topic} article on System Update India",
            "intro": f"Introduction to {topic}",
            "feature_1": f"New features in {topic}",
            "feature_2": f"How {topic} works",
            "feature_3": f"{topic} update details",
            "conclusion": f"Final thoughts on {topic}"
        }
        return captions.get(img_type, f"{topic} image")

    def _generate_description(self, topic: str, img_type: str) -> str:
        """Generate image description for SEO"""
        return f"High-quality image illustrating {topic}. Part of System Update India's coverage of {topic}."

    def get_seo_image_data(self, images: List[Dict]) -> Dict:
        """Get structured SEO data for all images"""
        return {
            "featured_image": images[0] if len(images) > 0 else None,
            "content_images": images[1:] if len(images) > 1 else [],
            "total_images": len(images),
            "has_featured": len(images) > 0,
            "has_content": len(images) > 1
        }


class HigherfieldImageGenerator(SEImageGenerator):
    """Higherfield/Midjourney style image generator"""

    def __init__(self):
        super().__init__()

        # Higherfield style presets
        self.higherfield_presets = {
            "photo_realistic": "--style photo-realistic --ar 16:9 --v 6",
            "vivid": "--style vivid --ar 16:9 --q 2 --v 6",
            "mini": "--style mini --ar 1:1 --v 6",
            "cinematic": "--style cinematic --ar 21:9 --v 6",
            "editorial": "--style editorial --ar 4:3 --v 6"
        }

    def _build_higherfield_prompt(self, topic: str, img_type: Dict, style: Dict) -> str:
        """Build Higherfield quality prompt"""

        preset = self._get_preset_for_type(img_type["name"])

        prompt = f"""
{topic}, {preset}

Higherfield/Midjourney V6 quality standards:
- Photorealistic rendering
- Professional photography
- Cinematic composition
- Dynamic lighting
- Sharp focus, 8K resolution
- Clean minimal background
- Tech blog aesthetic
- No text, no watermark
- Copyright-free commercial use

Subject: {style['theme']}
Colors: {style['colors']}
Elements: {style['elements']}
"""

        return prompt.strip()

    def _get_preset_for_type(self, img_name: str) -> str:
        """Get Higherfield preset for image type"""
        presets = {
            "featured": "vivid --ar 16:9",
            "intro": "editorial --ar 4:3",
            "feature_1": "cinematic --ar 21:9",
            "feature_2": "photo-realistic --ar 4:3",
            "feature_3": "vivid --ar 16:9",
            "conclusion": "mini --ar 1:1"
        }
        return presets.get(img_name, "vivid --ar 16:9")


def test_image_generator():
    """Test the image generator"""
    generator = SEImageGenerator()
    higherfield = HigherfieldImageGenerator()

    print("=" * 60)
    print("TESTING SEO IMAGE GENERATOR")
    print("=" * 60)

    # Test with Windows topic
    images = generator.generate_post_images(
        topic="Windows 11 May 2026 Update",
        platform="windows",
        count=4
    )

    print(f"\n[OK] Generated {len(images)} images")

    for img in images:
        print(f"\n  Image: {img.get('filename')}")
        print(f"  Type: {img.get('img_type')}")
        print(f"  Alt: {img.get('alt_text')[:50]}...")
        print(f"  Path: {img.get('path')}")

    # Get SEO data
    seo_data = generator.get_seo_image_data(images)
    print(f"\n[SEO DATA]")
    print(f"  Featured: {'Yes' if seo_data['has_featured'] else 'No'}")
    print(f"  Content Images: {seo_data['total_images'] - 1}")
    print(f"  Total: {seo_data['total_images']}")


if __name__ == "__main__":
    test_image_generator()


# Alias for backwards compatibility
ImageGenerator = SEImageGenerator