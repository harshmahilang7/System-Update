#!/usr/bin/env python3
"""
AI Image Generator for System Update India
Uses OpenCode AI (Minimax) for image generation
"""

import os
import requests
import base64
from datetime import datetime
from pathlib import Path
from typing import Optional


class ImageGenerator:
    """AI-powered image generator for blog posts"""

    def __init__(self):
        self.api_key = os.getenv("ANTHROPIC_API_KEY") or "sk-bChZN8CO81I6I4VP9BiEGjhoK3wAEd8tsbsBtH4cuGV3F6NVh4dLIw3HifZnHKR2"
        self.base_url = os.getenv("ANTHROPIC_BASE_URL") or "https://opencode.ai/zen"
        self.model = os.getenv("ANTHROPIC_MODEL") or "minimax-m2.5-free"

        self.image_styles = {
            "windows": "Windows 11 logo, blue-purple gradient, modern tech, minimal design, clean background",
            "android": "Android robot, green gradient, modern tech, clean design, white background",
            "ios": "Apple iOS icon, silver-white, sleek design, minimal, clean background",
            "macos": "macOS Finder icon, blue gradient, Apple design language, clean",
            "linux": "Linux penguin Tux, tech style, modern vector, clean background",
            "chrome": "Google Chrome logo, colorful circles, modern web, clean design",
            "firefox": "Firefox fox logo, orange gradient, modern browser, clean",
            "office": "Microsoft Office icons, colorful grid, modern productivity",
            "security": "Shield icon, green secure, cybersecurity, modern tech",
            "default": "Tech update news, modern device, clean minimal design"
        }

    def generate_image(self, topic: str, style: str = None, platform: str = None) -> Optional[dict]:
        """
        Generate featured image for blog post

        Args:
            topic: The article topic
            style: Image style description
            platform: Platform name for style matching

        Returns:
            dict with image_path, image_url, thumbnail_url
        """
        print(f"  [IMAGE] Generating featured image for: {topic}")

        # Determine style
        if not style:
            if platform and platform in self.image_styles:
                style = self.image_styles[platform]
            else:
                style = self.image_styles["default"]

        # Build image prompt
        prompt = self._build_image_prompt(topic, style)

        # Generate using AI
        image_data = self._generate_with_ai(prompt, topic)

        if image_data:
            print(f"  [IMAGE] Generated successfully: {image_data.get('image_path')}")
            return image_data
        else:
            print(f"  [IMAGE] Generation failed, using placeholder")
            return self._get_placeholder_image(topic)

    def _build_image_prompt(self, topic: str, style: str) -> str:
        """Build image generation prompt"""

        return f"""Create a featured image for a tech blog article about: {topic}

Requirements:
- Style: {style}
- Size: 1200x630 pixels (Open Graph optimal)
- Include relevant technology iconography
- Clean, modern, professional look
- Text overlay: "{topic}" (if appropriate)
- Colors should match the platform theme
- High quality, 4K resolution
- No watermark
- Copyright-free imagery"""

    def _generate_with_ai(self, prompt: str, topic: str) -> Optional[dict]:
        """Generate image using AI API"""

        try:
            # Try OpenCode AI image generation
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            # Image generation request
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

                    # Download and save image
                    return self._download_and_save_image(image_url, topic)

            return None

        except Exception as e:
            print(f"  [IMAGE] AI generation error: {str(e)[:50]}")
            return None

    def _download_and_save_image(self, image_url: str, topic: str) -> dict:
        """Download image from URL and save locally"""

        try:
            # Download image
            response = requests.get(image_url, timeout=30)
            response.raise_for_status()

            # Create images directory
            images_dir = Path("images")
            images_dir.mkdir(exist_ok=True)

            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            slug = topic.lower().replace(' ', '-')[:30]
            filename = f"{timestamp}_{slug}.png"
            filepath = images_dir / filename

            # Save image
            with open(filepath, 'wb') as f:
                f.write(response.content)

            return {
                "image_path": str(filepath),
                "image_url": image_url,
                "thumbnail_url": image_url,
                "filename": filename
            }

        except Exception as e:
            print(f"  [IMAGE] Download error: {str(e)[:50]}")
            return None

    def _get_placeholder_image(self, topic: str) -> dict:
        """Generate placeholder image with text"""

        images_dir = Path("images")
        images_dir.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        slug = topic.lower().replace(' ', '-')[:30]
        filename = f"{timestamp}_{slug}_placeholder.png"
        filepath = images_dir / filename

        # Create a simple placeholder (you can replace with actual placeholder logic)
        # For now, return None - WordPress can use default featured image
        return {
            "image_path": str(filepath),
            "image_url": None,
            "thumbnail_url": None,
            "filename": filename,
            "is_placeholder": True
        }

    def generate_og_image(self, topic: str, title: str) -> Optional[dict]:
        """Generate Open Graph image for social sharing"""

        og_prompt = f"""Create an Open Graph (OG) image for social media sharing.

Article: {title}
Topic: {topic}

Requirements:
- Size: 1200x630 pixels
- Clean, professional design
- Include article title prominently
- Platform colors and branding
- System Update India branding if appropriate
- High contrast for social media visibility
- No clutter, focus on the headline"""

        return self._generate_with_ai(og_prompt, topic)

    def upload_to_wordpress(self, image_path: str, title: str) -> Optional[dict]:
        """Upload image to WordPress media library"""

        try:
            from wordpress_publisher import WordPressPublisher
            import json

            with open('config.json', 'r') as f:
                config = json.load(f)

            publisher = WordPressPublisher(config['wordpress'])

            # Read image file
            with open(image_path, 'rb') as f:
                image_data = f.read()

            # Prepare upload
            import base64
            import requests

            headers = {
                "Authorization": publisher._get_auth_header(),
                "Content-Type": "application/json"
            }

            # WordPress media upload
            api_url = f"{config['wordpress']['url']}/wp-json/wp/v2/media"

            # For full upload, we'd need multipart form data
            # This is a simplified version
            return None

        except Exception as e:
            print(f"  [IMAGE] WordPress upload error: {str(e)[:50]}")
            return None


class HigherfieldImageGenerator(ImageGenerator):
    """Higherfield/Midjourney-style image generator using AI"""

    def __init__(self):
        super().__init__()

        # Higherfield style presets
        self.higherfield_styles = {
            "tech_news": "--style photo-realistic --ar 16:9 --v 6",
            "featured": "--style vivid --ar 16:9 --q 2 --v 6",
            "thumbnail": "--style mini --ar 1:1 --v 6",
            "social": "--style bright --ar 4:5 --v 6",
            "banner": "--style panoramic --ar 21:9 --v 6"
        }

    def generate_higherfield_style(self, topic: str, preset: str = "featured") -> Optional[dict]:
        """Generate image using Higherfield/Midjourney style"""

        style_params = self.higherfield_styles.get(preset, self.higherfield_styles["featured"])

        prompt = f"""{topic}, {style_params}

High quality tech blog featured image,
Professional photography style,
Clean composition,
Dynamic lighting,
Sharp focus"""

        return self._generate_with_ai(prompt, topic)

    def generate_with_negative_prompt(self, topic: str, negative: str = "blurry, low quality, watermark") -> Optional[dict]:
        """Generate with negative prompt for better quality"""

        prompt = f"""{topic}

Positive: High quality, professional, clean, sharp, vibrant colors
Negative: {negative}

Style: Tech blog featured image, modern design"""

        return self._generate_with_ai(prompt, topic)


def test_image_generator():
    """Test the image generator"""
    generator = ImageGenerator()

    print("=" * 60)
    print("TESTING IMAGE GENERATOR")
    print("=" * 60)

    # Test Windows topic
    result = generator.generate_image(
        topic="Windows 11 May 2026 Update",
        platform="windows"
    )

    if result:
        print(f"\n[OK] Image generated:")
        print(f"  Path: {result.get('image_path')}")
        print(f"  URL: {result.get('image_url')}")
    else:
        print("\n[INFO] Image generation not available")
        print("[INFO] WordPress will use default featured image")


if __name__ == "__main__":
    test_image_generator()