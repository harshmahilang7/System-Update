#!/usr/bin/env python3
"""
Higgsfield AI Image Generator for System Update India
Uses Higgsfield CLI for image generation with watermark
"""

import os
import subprocess
import json
import platform
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict


class HiggsfieldImageGenerator:
    """Generate images using Higgsfield AI CLI"""

    def __init__(self):
        self.is_windows = platform.system() == "Windows"

        # Image types for blog posts (3-5 per article)
        self.image_types = [
            {"name": "featured", "prompt_suffix": "featured image for tech blog article, header image, 16:9 aspect ratio, pure visual only, no text, no UI elements, no interface, no selection highlight, clean professional design"},
            {"name": "intro", "prompt_suffix": "introduction illustration for tech article, overview visual, pure visual only, no text, no UI elements, no interface, no selection highlight, clean modern style"},
            {"name": "feature_1", "prompt_suffix": "feature highlight illustration, showing new functionality, pure visual only, no text, no UI elements, no interface, no selection highlight, tech illustration"},
            {"name": "feature_2", "prompt_suffix": "technical illustration of software features, detailed view, pure visual only, no text, no UI elements, no interface, no selection highlight, professional"},
            {"name": "conclusion", "prompt_suffix": "conclusion summary visual, wrap-up illustration, pure visual only, no text, no UI elements, no interface, no selection highlight, final thoughts"},
        ]

        # Platform styles
        self.platform_styles = {
            "windows": "Windows 11 Fluent Design, Microsoft blue-purple gradient, modern desktop UI, sleek",
            "android": "Android Material Design 3, Google green-teal colors, modern mobile interface, clean",
            "ios": "Apple iOS, silver-white iPhone design, sleek minimal Apple aesthetics",
            "macos": "macOS Sonoma, Apple desktop with widgets, glass morphism, modern Mac interface",
            "linux": "Linux desktop environment, Tux penguin, terminal window, open source software",
            "chrome": "Google Chrome browser, colorful logo, clean web interface, modern browser",
            "firefox": "Mozilla Firefox, fox logo, orange browser, modern web browser design",
            "office": "Microsoft Office 365, colorful productivity icons, Word Excel PowerPoint, modern",
            "security": "cybersecurity concept, shield with lock, secure protection, digital security"
        }

    def generate_image(self, prompt: str, output_path: str) -> Optional[str]:
        """
        Generate a single image using Higgsfield CLI

        Args:
            prompt: Image description prompt
            output_path: Where to save the image

        Returns:
            Path to saved image or None
        """
        try:
            print(f"  [HF] Generating: {prompt[:50]}...")

            # Build Higgsfield command using correct syntax
            cmd = f'& {{higgsfield generate create gpt_image_2 --prompt "{prompt}" --aspect_ratio 16:9 --resolution 2k --wait}}'

            # Run command via PowerShell
            result = subprocess.run(
                ["powershell", "-NoProfile", "-Command", cmd],
                capture_output=True,
                text=True,
                timeout=300,
                shell=False
            )

            if result.returncode == 0:
                output = result.stdout.strip()

                # Extract URL from output
                image_url = self._extract_url(output)

                if image_url:
                    # Download and save the image
                    saved_path = self._download_image(image_url, output_path)
                    if saved_path:
                        print(f"  [HF] Saved: {saved_path}")
                        return saved_path

                print(f"  [HF] Command succeeded, output: {output[:100]}")
                return output_path

            else:
                print(f"  [HF] Error: {result.stderr[:100] if result.stderr else result.stdout[:100]}")
                return None

        except subprocess.TimeoutExpired:
            print(f"  [HF] Generation timeout (5 min)")
            return None
        except FileNotFoundError:
            print(f"  [HF] CLI not found. Install Higgsfield CLI")
            return None
        except Exception as e:
            print(f"  [HF] Error: {str(e)[:50]}")
            return None

    def _extract_url(self, output: str) -> Optional[str]:
        """Extract image URL from Higgsfield output"""
        import re

        # Look for URL patterns
        url_pattern = r'https?://[^\s]+\.(png|jpg|jpeg|webp)'
        match = re.search(url_pattern, output, re.IGNORECASE)
        if match:
            return match.group(0)

        # Try to find any Higgsfield URL
        url_pattern2 = r'https?://[^\s]+'
        for match2 in re.finditer(url_pattern2, output):
            url = match2.group(0)
            if 'higgsfield' in url.lower() or 'cloudfront' in url.lower():
                return url

        return None

    def _download_image(self, url: str, output_path: str) -> Optional[str]:
        """Download image from URL, add watermark, and save locally"""
        import requests

        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()

            # Ensure output directory exists
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)

            # Add watermark to the image
            watermarked_path = self._add_watermark(response.content, output_path)

            return watermarked_path

        except Exception as e:
            print(f"  [HF] Download error: {str(e)[:50]}")
            return None

    def _add_watermark(self, image_data: bytes, output_path: str) -> Optional[str]:
        """Add systemupdate.in watermark to image"""
        from PIL import Image, ImageDraw, ImageFont
        import io

        try:
            # Open image from bytes
            img = Image.open(io.BytesIO(image_data)).convert("RGBA")

            # Create watermark overlay
            overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            draw = ImageDraw.Draw(overlay)

            # Watermark settings
            watermark_text = "systemupdate.in"
            margin = 20

            # Try to get a font, fallback to default if not available
            try:
                # Use a larger font size for visibility
                font_size = max(int(img.width / 40), 16)
                font = ImageFont.truetype("arial.ttf", font_size)
            except:
                font = ImageFont.load_default()

            # Get text bounding box
            bbox = draw.textbbox((0, 0), watermark_text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]

            # Position in right bottom corner with margin
            x = img.width - text_width - margin
            y = img.height - text_height - margin

            # Draw semi-transparent background for text readability
            bg_padding = 8
            bg_box = (
                x - bg_padding,
                y - bg_padding,
                x + text_width + bg_padding,
                y + text_height + bg_padding
            )
            draw.rectangle(bg_box, fill=(0, 0, 0, 128))

            # Draw watermark text - white with slight transparency
            draw.text((x, y), watermark_text, font=font, fill=(255, 255, 255, 220))

            # Composite watermark onto image
            img = Image.alpha_composite(img, overlay)

            # Convert back to RGB for PNG saving
            if img.mode == "RGBA":
                background = Image.new("RGB", img.size, (255, 255, 255))
                background.paste(img, mask=img.split()[3])
                img = background

            # Save the watermarked image
            img.save(output_path, "PNG")

            return output_path

        except ImportError:
            # PIL not available, save without watermark
            print("  [HF] PIL not available, saving without watermark")
            with open(output_path, 'wb') as f:
                f.write(image_data)
            return output_path
        except Exception as e:
            print(f"  [HF] Watermark error: {str(e)[:50]}")
            # Save original if watermark fails
            with open(output_path, 'wb') as f:
                f.write(image_data)
            return output_path

    def generate_post_images(self, topic: str, platform: str = "windows", count: int = 4) -> List[Dict]:
        """
        Generate multiple SEO images for a blog post

        Args:
            topic: Article topic
            platform: Platform for styling
            count: Number of images (3-5)

        Returns:
            List of generated image info
        """
        print(f"  [HF] Generating {count} images for: {topic}")

        images = []
        style = self.platform_styles.get(platform, self.platform_styles["windows"])

        for i, img_type in enumerate(self.image_types[:count]):
            # Build prompt - explicitly exclude text, UI elements, selection highlights
            # Use clean artwork focus - no screenshots
            prompt = f"""Minimalist abstract tech artwork for: {topic}.
Pure decorative illustration, clean vector art style, no realistic UI.
Style: {style}.
Color palette: modern tech colors, gradient background.
NO: text, words, screenshots, UI elements, interfaces, buttons, checkboxes, menus, cursors, selections, highlighted items, small icons, toolbars.
YES: abstract shapes, geometric patterns, gradient flows, artistic compositions, large visual elements.
Format: clean illustration, 4K quality, no photography."""

            # Output path
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            slug = self._slugify(topic)
            filename = f"{timestamp}_{slug}_{img_type['name']}.png"
            output_dir = Path("images")
            output_dir.mkdir(exist_ok=True)
            output_path = str(output_dir / filename)

            # Generate
            result = self.generate_image(prompt, output_path)

            if result:
                images.append({
                    "path": result,
                    "filename": filename,
                    "type": img_type["name"],
                    "alt_text": f"{topic}",
                    "prompt": prompt
                })

        return images

    def _slugify(self, text: str) -> str:
        """Convert text to filename-safe slug"""
        import re
        text = text.lower()
        text = re.sub(r'[^\w\s-]', '', text)
        text = re.sub(r'[-\s]+', '-', text)
        return text[:40]


def test_higgsfield():
    """Test Higgsfield CLI"""
    print("=" * 60)
    print("TESTING HIGGSFIELD CLI")
    print("=" * 60)

    gen = HiggsfieldImageGenerator()

    # Check if CLI is available
    try:
        result = subprocess.run(
            "higgsfield --version",
            capture_output=True,
            text=True,
            timeout=10,
            shell=True
        )
        if result.returncode == 0:
            print(f"[OK] Higgsfield CLI: {result.stdout.strip()}")
        else:
            print("[WARN] Higgsfield CLI not responding")
            print(f"Stderr: {result.stderr}")
    except FileNotFoundError:
        print("[WARN] Higgsfield CLI not found")
    except Exception as e:
        print(f"[WARN] Could not test CLI: {e}")


if __name__ == "__main__":
    test_higgsfield()
