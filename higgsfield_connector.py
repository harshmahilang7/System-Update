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

        # Image types for blog posts - matching new prompt system
        # Naming: featured (hero), intro, feature_1, feature_2, conclusion
        self.image_types = [
            {"name": "featured", "description": "Hero image - editorial photorealistic"},
            {"name": "intro", "description": "Introduction - lifestyle/context"},
            {"name": "feature_1", "description": "Feature image 1 - device/technical"},
            {"name": "feature_2", "description": "Feature image 2 - practical application"},
            {"name": "conclusion", "description": "Conclusion - forward-looking visual"},
        ]

        # Platform styles - photorealistic editorial
        self.platform_styles = {
            "windows": "Modern laptop or desktop computer showing Windows 11 interface, sleek Microsoft Surface device, blue-purple ambient lighting, professional tech workspace",
            "android": "Modern Android smartphone in hand, Google Pixel or Samsung Galaxy device, clean tech lifestyle setting, green-teal accent lighting",
            "ios": "Apple iPhone or MacBook in premium setting, Apple Store or workspace environment, silver-white lighting, minimalist Apple aesthetic",
            "macos": "Apple Mac desktop in modern office, glass morphism UI visible, clean workspace with natural light",
            "linux": "Developer workstation with Linux terminal, open-source coding environment, modern tech workspace",
            "chrome": "Laptop or desktop with Chrome browser open, modern web interface, colorful Google workspace",
            "firefox": "Computer with Firefox browser, modern browsing setup, orange accent lighting",
            "office": "Modern office workspace with laptop showing Microsoft Office apps, productivity setup, clean business environment",
            "security": "Modern cybersecurity scene, clean secure workspace, shield or lock visual elements, blue security lighting"
        }

        # Featured image prompt - photorealistic editorial hero
        self.featured_prompt = """Create a highly realistic, photorealistic blog featured image in editorial style for an article about {topic}. The image should feel premium, modern, and visually compelling — suitable for a professional news/blog header.

IMPORTANT FLEXIBILITY:
- Humans are OPTIONAL — you can include them but they are NOT required
- Professional workspace is NOT required — mix it up with varied settings
- Vary the environment based on the topic: abstract tech patterns, nature+tech fusion, urban scenes, clean minimal backgrounds, product shots, or conceptual visuals
- The image should match the ARTICLE CONTENT, not just show generic office场景

Visual approach:
- Choose ONE compelling visual direction that represents the topic
- Use authentic, detailed elements relevant to {topic}
- Natural lighting from realistic light sources
- Cinematic depth of field, sharp focus on main subject

Style requirements:
- Photorealistic, ultra detailed, cinematic lighting
- HDR quality, realistic shadows and reflections
- Premium blog aesthetic, balanced color grading
- Modern website hero image style
- NO cartoon, illustration, or cartoonish look
- NO exaggerated YouTube thumbnail effects
- NO text or words in the image

Aspect ratio: 16:9 wide banner
Quality: Ultra HD, 4K, highly detailed, professional editorial photography style"""

        # Content image prompts - realistic supporting visuals
        self.content_prompts = {
            "intro": """Photorealistic introduction image for a blog article about {topic}. Show a compelling visual that sets the scene — this could be a conceptual shot, abstract tech pattern, nature+tech fusion, clean minimal product shot, or a relevant real-world scenario. Humans and workspaces are NOT required — choose what best fits the topic.

Style: Professional photography, photorealistic, natural lighting, clean modern aesthetic, no text, no UI mockups. 16:9 aspect ratio, 4K quality, editorial style.""",

            "feature_1": """Photorealistic feature image for technical section of an article about {topic}. Show relevant technical visual — this could be: device/product shot, software interface, abstract representation, data visualization concept, close-up detail, or symbolic imagery. Humans and office workspace are NOT required — pick what represents the topic best.

Style: Professional product photography, photorealistic, clean setup, natural lighting. No cartoon or illustration. 16:9, 4K quality.""",

            "feature_2": """Photorealistic supporting image for an article about {topic}. Show practical application, comparison, or example in a visually interesting way. Options: product shots, conceptual visuals, comparison diagram (as photo), relevant environment, or abstract representation. NOT restricted to devices or office settings.

Style: Photorealistic, professional setup, natural lighting, clean modern look. 16:9, 4K.""",

            "conclusion": """Photorealistic conclusion image for an article about {topic}. Show a forward-looking or summary visual. This could be: clean minimal background, abstract tech art, positive mood scene, conceptual future visualization, or relevant symbolic imagery. Humans and professional workspaces are OPTIONAL, not required.

Style: Professional editorial photography, premium aesthetic, photorealistic, natural lighting, realistic depth. No text, no icons. 16:9 aspect ratio, 4K quality."""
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

            # Build Higgsfield command - Low quality, 1K for credit savings
            # Use triple quotes for proper PowerShell escaping
            escaped_prompt = prompt.replace('"', '""').replace("'", "''").replace("\n", " ").replace("—", "-").replace("–", "-")

            cmd = f'higgsfield generate create gpt_image_2 --prompt "{escaped_prompt}" --aspect_ratio 16:9 --resolution 1k --quality low --wait'

            # Run command via PowerShell - use list form to avoid shell parsing issues
            result = subprocess.run(
                ['powershell', '-NoProfile', '-Command', cmd],
                capture_output=True,
                text=True,
                timeout=300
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

                # No URL found but command succeeded - check output for clues
                print(f"  [HF] Command succeeded but no URL extracted")
                print(f"  [HF] Output: {output[:200]}")
                return None

            else:
                stderr = result.stderr.strip() if result.stderr else ""
                stdout = result.stdout.strip() if result.stdout else ""
                print(f"  [HF] Error (code {result.returncode})")
                if stderr:
                    print(f"  [HF] stderr: {stderr[:150]}")
                if stdout:
                    print(f"  [HF] stdout: {stdout[:150]}")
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

        if not output:
            return None

        # Look for URL patterns with image extensions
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

        # Try to find any generic https URL as fallback
        url_pattern3 = r'https://[^\s"\'<>]+'
        match3 = re.search(url_pattern3, output)
        if match3:
            return match3.group(0)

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
        Uses photorealistic editorial style for premium blog appearance

        Args:
            topic: Article topic
            platform: Platform for styling
            count: Number of images (3-5)

        Returns:
            List of generated image info
        """
        print(f"  [HF] Generating {count} photorealistic images for: {topic}")

        images = []
        platform_style = self.platform_styles.get(platform, self.platform_styles["windows"])

        # Image type order: featured, intro, feature_1, feature_2, conclusion
        image_order = ["featured", "intro", "feature_1", "feature_2", "conclusion"]

        for i in range(count):
            img_type_name = image_order[i] if i < len(image_order) else f"image_{i}"

            # Build prompt based on image type
            if img_type_name == "featured":
                # Featured image - full editorial prompt
                prompt = self.featured_prompt.format(topic=topic)
            elif img_type_name in self.content_prompts:
                # Content images - use specific prompts
                prompt = self.content_prompts[img_type_name].format(topic=topic)
            else:
                # Fallback - use intro style
                prompt = self.content_prompts["intro"].format(topic=topic)

            # Add platform-specific details for featured image
            if img_type_name == "featured":
                prompt += f"\n\nAdditional context: {platform_style}"

            # Output path
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            slug = self._slugify(topic)
            filename = f"{timestamp}_{slug}_{img_type_name}.png"
            output_dir = Path("images").resolve()
            output_dir.mkdir(exist_ok=True)
            output_path = str(output_dir / filename)

            print(f"  [HF] Generating {img_type_name} image...")

            # Generate
            result = self.generate_image(prompt, output_path)

            if result:
                images.append({
                    "path": result,
                    "filename": filename,
                    "type": img_type_name,
                    "alt_text": f"{topic}",
                    "prompt": prompt[:200] + "..."  # Truncate for storage
                })
                print(f"  [HF] Generated: {img_type_name}")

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
