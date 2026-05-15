#!/usr/bin/env python3
"""
WordPress Publisher - Complete SEO Implementation
Based on System Update India SEO Checklist
- H1/H2/H3 hierarchy
- FAQ accordion
- Schema markup (Article, HowTo, FAQ, NewsArticle)
- Image SEO with alt text
- Yoast/RankMath compatible meta
"""

import base64
import json
import os
import requests
from datetime import datetime
from typing import List, Dict, Optional


class WordPressPublisher:
    """WordPress REST API Publisher with Complete SEO"""

    def __init__(self, config):
        self.url = config['url'].rstrip('/')
        self.username = config.get('username', '')
        self.app_password = config.get('application_password', '')
        self.api_url = f"{self.url}/wp-json/wp/v2"

    def _get_auth_header(self):
        """Generate Basic auth header"""
        credentials = f"{self.username}:{self.app_password}"
        encoded = base64.b64encode(credentials.encode()).decode()
        return f"Basic {encoded}"

    def _get_headers(self):
        """Get HTTP headers"""
        return {
            "Authorization": self._get_auth_header(),
            "Content-Type": "application/json",
            "Accept": "application/json"
        }

    def _get_headers_multipart(self):
        """Get HTTP headers for multipart upload"""
        return {
            "Authorization": self._get_auth_header(),
            "Accept": "application/json"
        }

    def upload_media(self, file_path: str, title: str = "", alt_text: str = "") -> Optional[Dict]:
        """Upload image to WordPress media library"""
        try:
            import os
            import shutil

            if not os.path.exists(file_path):
                print(f"  [WP] File not found: {file_path}")
                return None

            # Prepare image (resize if too large)
            prepared_path = self._prepare_image_for_upload(file_path)
            is_temp = prepared_path != file_path

            # Read file
            with open(prepared_path, 'rb') as f:
                file_data = f.read()

            file_name = os.path.basename(file_path)
            mime_type = self._get_mime_type(file_path)

            # Prepare multipart form data
            files = {
                'file': (file_name, file_data, mime_type),
            }

            data = {
                'title': title or file_name,
                'alt_text': alt_text,
                'caption': '',
                'description': '',
            }

            # Upload to WordPress with longer timeout
            print(f"  [WP] Uploading {len(file_data) / 1024:.1f} KB...")
            response = requests.post(
                f"{self.api_url}/media",
                headers=self._get_headers_multipart(),
                files=files,
                data=data,
                timeout=180  # 3 minutes timeout
            )

            # Clean up temp file
            if is_temp and os.path.exists(prepared_path):
                os.remove(prepared_path)

            if response.status_code in [200, 201]:
                result = response.json()
                print(f"  [WP] Uploaded: {result.get('source_url', '')[:50]}...")
                return {
                    "id": result.get('id'),
                    "url": result.get('source_url'),
                    "alt": result.get('alt_text', ''),
                    "title": result.get('title', {}).get('rendered', ''),
                }
            else:
                print(f"  [WP] Upload error: {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"  [WP] Error details: {error_data}")
                except:
                    print(f"  [WP] Response: {response.text[:200]}")
                return None

        except Exception as e:
            print(f"  [WP] Media upload error: {str(e)[:50]}")
            return None

    def _get_mime_type(self, file_path: str) -> str:
        """Get MIME type from file extension"""
        import os
        ext = os.path.splitext(file_path)[1].lower()

        mime_types = {
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.gif': 'image/gif',
            '.webp': 'image/webp',
        }

        return mime_types.get(ext, 'application/octet-stream')

    def _prepare_image_for_upload(self, file_path: str, max_width: int = 1200) -> str:
        """Resize image if too large for faster upload"""
        from PIL import Image
        import os

        try:
            img = Image.open(file_path)

            # Only resize if wider than max_width
            if img.width > max_width:
                ratio = max_width / img.width
                new_height = int(img.height * ratio)
                img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)

                # Save to temp file
                temp_path = file_path.replace('.png', '_temp.png')
                img.save(temp_path, 'PNG', optimize=True)
                return temp_path

            return file_path
        except Exception as e:
            print(f"  [WP] Image resize error: {str(e)[:50]}")
            return file_path

    def upload_article_images(self, article_data: dict) -> dict:
        """Upload all article images to WordPress and update article_data"""
        images = article_data.get('images', [])
        if not images:
            return article_data

        print(f"  [WP] Uploading {len(images)} images to WordPress...")

        uploaded_images = []

        for i, img in enumerate(images):
            # Get file path from img dict
            file_path = img.get('path', '')
            print(f"  [WP] Image {i+1} path: {file_path}")
            if not file_path:
                print(f"  [WP] Skipping image {i+1}: no path defined")
                continue
            if not os.path.exists(file_path):
                print(f"  [WP] Skipping image {i+1}: file not found at {file_path}")
                print(f"  [WP] Current dir: {os.getcwd()}")
                continue

            # Upload to WordPress
            title = img.get('alt_text', f'Image {i+1}')
            alt_text = img.get('alt_text', title)

            result = self.upload_media(file_path, title=title, alt_text=alt_text)

            if result:
                img['url'] = result['url']
                img['wordpress_id'] = result['id']
                uploaded_images.append(img)
                print(f"  [WP] [{i+1}/{len(images)}] {result['url'][:60]}...")
            else:
                print(f"  [WP] Failed to upload image {i+1}")

        # Update article_data with uploaded images
        article_data['images'] = uploaded_images

        return article_data

    def test_connection(self):
        """Test WordPress connection"""
        try:
            response = requests.get(
                f"{self.api_url}/users/me",
                headers=self._get_headers(),
                timeout=10
            )
            if response.status_code == 200:
                user_data = response.json()
                return {
                    "success": True,
                    "user": user_data.get('name', 'Unknown'),
                    "id": user_data.get('id', 1)
                }
            else:
                return {"success": False, "error": f"HTTP {response.status_code}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def format_content(self, article_data: dict) -> str:
        """
        Format article content with complete SEO structure:
        - H1, H2, H3 hierarchy
        - FAQ in accordion format
        - Image placeholders with SEO alt text
        - Proper paragraph formatting
        """

        content = article_data.get('content', '')

        # Handle None or empty content
        if not content:
            return "<p>Content unavailable.</p>"

        # Format headings
        formatted = self._format_headings(content)

        # Add image placeholders with SEO data
        formatted = self._add_seo_images(formatted, article_data)

        # Convert to HTML
        formatted = self._convert_to_html(formatted)

        # Wrap FAQ in accordion
        formatted = self._wrap_faq_accordion(formatted)

        # Add internal/external links
        formatted = self._add_seo_links(formatted, article_data)

        return formatted

    def _format_headings(self, content: str) -> str:
        """Ensure proper heading hierarchy - content starts with H2, not H1"""

        lines = content.split('\n')
        result = []

        for line in lines:
            stripped = line.strip()

            # H1 (##) -> H2 in content (since WordPress title is H1)
            if stripped.startswith('## '):
                result.append(f"<h2>{stripped[3:]}</h2>")
            # H2 (###) -> H3 in content
            elif stripped.startswith('### '):
                result.append(f"<h3>{stripped[4:]}</h3>")
            # H3 (####) -> H4 in content
            elif stripped.startswith('#### '):
                result.append(f"<h4>{stripped[5:]}</h4>")
            # H4+ - Convert to bold (not valid in SEO)
            elif stripped.startswith('##### '):
                result.append(f"<strong>{stripped[6:]}</strong>")
            # Regular content
            elif stripped:
                result.append(stripped)
            else:
                result.append('')

        return '\n\n'.join(result)

    def _add_seo_images(self, content: str, article_data: dict) -> str:
        """Add SEO-optimized image placeholders in random positions"""

        import re
        import random

        images = article_data.get('images', [])
        if not images:
            return content

        primary_keyword = article_data.get('primary_keyword', '')
        topic = article_data.get('title', '')

        # Get all H2 positions in content
        h2_positions = [m.start() for m in re.finditer(r'<h2>', content)]

        if not h2_positions:
            return content

        # Featured image at the top (before first H2)
        if len(images) >= 1:
            featured = images[0]
            featured_html = f'''
<div class="featured-image">
    <img src="{featured.get('url', '')}" alt="{featured.get('alt_text', primary_keyword)}" loading="lazy" />
</div>'''
            # Insert at the beginning, right after H1
            h1_end = content.find('</h1>')
            if h1_end > 0:
                content = content[:h1_end + 5] + '\n' + featured_html + content[h1_end + 5:]

        # Place remaining images AFTER paragraphs (not inside)
        if len(images) > 1:
            remaining_images = images[1:]
            random.shuffle(remaining_images)

            # Find positions AFTER </p> (between paragraphs)
            # Look for </p> followed by newline or space
            placement_positions = []

            # After H2 headings
            for match in re.finditer(r'</h2>\s*', content):
                placement_positions.append(match.end())

            # After paragraphs (position right after </p>)
            for match in re.finditer(r'</p>', content):
                placement_positions.append(match.end())

            # Shuffle positions for randomness
            random.shuffle(placement_positions)

            # Place each image at a unique position after paragraphs
            for idx, img in enumerate(remaining_images):
                img_html = f'''
<figure class="content-image">
    <img src="{img.get('url', '')}" alt="{img.get('alt_text', topic)}" loading="lazy" />
</figure>'''

                if placement_positions:
                    pos_idx = idx % len(placement_positions)
                    insert_pos = placement_positions[pos_idx]
                    # Insert AFTER the paragraph/heading (add newline before image)
                    content = content[:insert_pos] + '\n\n' + img_html + '\n\n' + content[insert_pos:]

        return content

    def _convert_to_html(self, content: str) -> str:
        """Convert markdown-like formatting to HTML"""

        import re

        lines = content.split('\n')
        result = []
        in_list = False
        in_paragraph = False

        for line in lines:
            # Skip if already HTML tag
            if line.startswith('<h') or line.startswith('<div') or line.startswith('<figure') or line.startswith('</'):
                if in_list:
                    result.append('</ul>')
                    in_list = False
                if in_paragraph:
                    result.append('</p>')
                    in_paragraph = False
                result.append(line)
                continue

            stripped = line.strip()

            # Empty line
            if not stripped:
                if in_list:
                    result.append('</ul>')
                    in_list = False
                if in_paragraph:
                    result.append('</p>')
                    in_paragraph = False
                continue

            # Headings: ### H3, #### H4
            heading_match = re.match(r'^(#{1,6})\s+(.+)$', stripped)
            if heading_match:
                level = len(heading_match.group(1))
                text = heading_match.group(2)
                if in_list:
                    result.append('</ul>')
                    in_list = False
                if in_paragraph:
                    result.append('</p>')
                    in_paragraph = False
                result.append(f'<h{level}>{text}</h{level}>')
                continue

            # Bold: **text**
            stripped = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', stripped)

            # Italic: *text*
            stripped = re.sub(r'\*(.+?)\*', r'<em>\1</em>', stripped)

            # Code: `code`
            stripped = re.sub(r'`(.+?)`', r'<code>\1</code>', stripped)

            # Unordered list items
            if stripped.startswith('- ') or stripped.startswith('* '):
                if not in_list:
                    result.append('<ul>')
                    in_list = True
                result.append(f'<li>{stripped[2:]}</li>')
            # Ordered list items
            elif stripped[0].isdigit() and '.' in stripped[:3]:
                if not in_list:
                    result.append('<ol>')
                    in_list = True
                result.append(f'<li>{stripped[stripped.find(".")+2:]}</li>')
            elif in_list:
                result.append('</ul>')
                in_list = False
                result.append(f'<p>{stripped}</p>')
                in_paragraph = True
            # Regular paragraph
            else:
                if not in_paragraph:
                    result.append('<p>')
                    in_paragraph = True
                result.append(stripped)

        # Close open tags
        if in_list:
            result.append('</ul>')
        if in_paragraph:
            result.append('</p>')

        return '\n'.join(result)

    def _wrap_faq_accordion(self, content: str) -> str:
        """
        Format FAQ section for WordPress Gutenberg Editor accordion.
        Uses WordPress's native "Details" block format so you can easily
        convert to accordion in the post editor.
        """
        import re

        # Handle None or empty content
        if not content:
            return content

        # Check if FAQ section exists
        has_faq_header = '### Frequently Asked Questions' in content or '<h3>Frequently Asked Questions</h3>' in content
        has_h4_questions = '<h4>' in content
        has_h3_questions = '<h3>' in content and 'Question' in content

        if not has_faq_header and not has_h4_questions and not has_h3_questions:
            return content

        # Find FAQ section - handle both markdown ### and HTML <h3>
        faq_header = None
        if '<h3>Frequently Asked Questions</h3>' in content:
            faq_header = '<h3>Frequently Asked Questions</h3>'
        elif '### Frequently Asked Questions' in content:
            faq_header = '### Frequently Asked Questions'

        if faq_header:
            parts = content.split(faq_header)
            before_faq = parts[0]
            faq_section = parts[1] if len(parts) > 1 else ''
        else:
            before_faq = content
            faq_section = ''

        # Format each FAQ as WordPress Gutenberg Details block
        formatted_faq = '<!-- wp:details -->\n'

        # Find all H4 questions (from #### in markdown)
        question_pattern = r'<h4>([^<]+)</h4>'
        questions = list(re.finditer(question_pattern, faq_section))

        # Also try H3 questions (from ### in markdown converted to <h3>)
        if not questions:
            question_pattern = r'<h3>([^<]+)</h3>'
            questions = list(re.finditer(question_pattern, faq_section))

        if questions:
            for idx, match in enumerate(questions):
                question = match.group(1)

                # Get answer text between this question and next
                start = match.end()
                end = questions[idx + 1].start() if idx + 1 < len(questions) else len(faq_section)
                answer_text = faq_section[start:end]

                # Clean the answer - keep paragraph tags but remove headings
                answer_text = re.sub(r'<h[34]>[^<]+</h[34]>', '', answer_text)
                answer_text = answer_text.strip()

                if question and answer_text:
                    # Wrap as Gutenberg Details block (native WordPress accordion)
                    formatted_faq += f'''<!-- wp:details -->
<div class="wp-block-details"><summary>{question}</summary><div class="wp-block-details__content">{answer_text}</div></div>
<!-- /wp:details -->\n'''

        formatted_faq += '<!-- /wp:details -->'

        return before_faq + '\n' + formatted_faq

    def _add_seo_links(self, content: str, article_data: dict) -> str:
        """Add internal and external SEO links"""

        primary_keyword = article_data.get('primary_keyword', '') or ''
        platform = (article_data.get('platform') or '').lower()
        title = (article_data.get('title') or '').lower()

        # Platform-specific official sources
        sources_map = {
            'windows': [
                ('https://blogs.windows.com/', 'Microsoft Windows Blog'),
                ('https://learn.microsoft.com/en-us/windows/', 'Microsoft Docs'),
                ('https://support.microsoft.com/windows', 'Windows Support'),
            ],
            'macos': [
                ('https://developer.apple.com/news/', 'Apple Developer News'),
                ('https://support.apple.com/macos', 'macOS Support'),
                ('https://apple.com/macos', 'macOS Overview'),
            ],
            'ios': [
                ('https://developer.apple.com/news/', 'Apple Developer News'),
                ('https://support.apple.com/ios', 'iOS Support'),
                ('https://apple.com/ios', 'iOS Overview'),
            ],
            'android': [
                ('https://developer.android.com/', 'Android Developers'),
                ('https://android.com/', 'Android Official'),
                ('https://support.google.com/pixel', 'Pixel Support'),
            ],
            'linux': [
                ('https://kernel.org/', 'Linux Kernel'),
                ('https://ubuntu.com/blog/', 'Ubuntu Blog'),
                ('https://linux.com/', 'Linux.com'),
            ],
            'chrome': [
                ('https://blog.google/products/chrome/', 'Chrome Blog'),
                ('https://developer.chrome.com/', 'Chrome Developers'),
            ],
            'firefox': [
                ('https://blog.mozilla.org/', 'Mozilla Blog'),
                ('https://support.mozilla.org/', 'Firefox Support'),
            ],
            'office': [
                ('https://blogs.microsoft.com/microsoft-365/', 'Microsoft 365 Blog'),
                ('https://learn.microsoft.com/office/', 'Microsoft Office Docs'),
            ],
            'security': [
                ('https://msrc.microsoft.com/update-guide/', 'Microsoft Security Guide'),
                ('https://cisa.gov/', 'CISA'),
                ('https://us-cert.cisa.gov/ncas/alerts', 'NCAS Alerts'),
            ],
        }

        # Detect platform from title if not set
        if not platform:
            title_lower = title
            for key in sources_map.keys():
                if key in title_lower:
                    platform = key
                    break

        # Get sources for platform, default to general tech sources
        sources = sources_map.get(platform, [
            ('https://techcrunch.com/', 'TechCrunch'),
            ('https://theverge.com/', 'The Verge'),
            ('https://wired.com/', 'Wired'),
        ])

        # Build sources HTML
        sources_html = '<div class="sources">\n    <h3>Official Sources</h3>\n    <ul>\n'
        for url, name in sources:
            sources_html += f'        <li><a href="{url}" target="_blank" rel="noopener">{name}</a></li>\n'
        sources_html += '    </ul>\n</div>'

        # Internal links
        platform_key = platform if platform else 'tech'
        internal_links = f'''
<div class="related-links">
    <h3>Related Updates</h3>
    <ul>
        <li><a href="/category/{platform_key}-updates/">More {platform_key.title()} Updates</a></li>
        <li><a href="/category/tech-updates/">All Tech Updates</a></li>
    </ul>
</div>'''

        # Add before conclusion or at end
        if '### Final Thoughts' in content:
            content = content.replace(
                '### Final Thoughts',
                f'{sources_html}\n\n### Final Thoughts'
            )
        else:
            content += f'\n\n{sources_html}'

        return content

    def format_seo_meta(self, article_data: dict) -> dict:
        """
        Format complete SEO metadata based on checklist:
        - SEO Title: Primary Keyword | Site Name (60 chars max)
        - Meta Description: 150-155 chars
        - Slug: lowercase-hyphens-only
        """

        primary_keyword = article_data.get('primary_keyword', '')
        title = article_data.get('title', '')

        # SEO Title
        seo_title = f"{primary_keyword} | SystemUpdate"
        if len(seo_title) > 60:
            seo_title = seo_title[:57] + "..."

        # Meta Description (150-155 chars)
        meta_desc = article_data.get('meta_desc', '')
        if not meta_desc or len(meta_desc) < 100:
            meta_desc = f"{primary_keyword} - Complete guide with installation steps, new features, and security fixes. Expert advice from System Update India."
        meta_desc = meta_desc[:155]
        if len(meta_desc) > 155:
            meta_desc = meta_desc[:152] + "..."

        # Slug
        slug = self._create_seo_slug(primary_keyword)

        return {
            'title': seo_title,
            'description': meta_desc,
            'slug': slug,
            'keywords': article_data.get('tags', ''),
            'author': 'Harsh Mahilang',
            'og_title': title[:60],
            'og_description': meta_desc[:155],
        }

    def _create_seo_slug(self, keyword: str) -> str:
        """Create SEO-friendly slug - complete with main keyword"""
        import re
        slug = keyword.lower()
        # Keep all words (don't remove stop words for complete slug)
        words = slug.split()
        slug = '-'.join(words)
        # Remove special chars but keep hyphens
        slug = re.sub(r'[^\w-]', '', slug)
        # Remove multiple hyphens
        while '--' in slug:
            slug = slug.replace('--', '-')
        # Keep slug descriptive but reasonable (80 chars max)
        return slug[:80]

    def generate_schema_markup(self, article_data: dict, schema_type: str = "Article") -> str:
        """
        Generate Schema.org JSON-LD markup
        Types: Article, HowTo, FAQPage, NewsArticle, TechArticle
        """

        primary_keyword = article_data.get('primary_keyword') or 'Tech Update'
        title = article_data.get('title') or 'Tech Update Article'
        meta_desc = (article_data.get('meta_desc') or 'Latest tech update from System Update India.')[:200]
        author = article_data.get('author') or 'Harsh Mahilang'
        category = article_data.get('category') or 'Tech Updates'

        # Base schema
        base_schema = {
            "@context": "https://schema.org",
            "@type": schema_type,
            "headline": title,
            "description": meta_desc,
            "author": {
                "@type": "Person",
                "name": author,
                "url": "https://systemupdate.in/about/"
            },
            "publisher": {
                "@type": "Organization",
                "name": "System Update India",
                "url": "https://systemupdate.in",
                "logo": {
                    "@type": "ImageObject",
                    "url": "https://systemupdate.in/logo.png"
                }
            },
            "datePublished": datetime.now().isoformat(),
            "dateModified": datetime.now().isoformat(),
            "mainEntityOfPage": {
                "@type": "WebPage",
                "@id": f"https://systemupdate.in/{article_data.get('slug', '')}/"
            }
        }

        # Add featured image
        images = article_data.get('images', [])
        if images and images[0].get('url'):
            base_schema["image"] = {
                "@type": "ImageObject",
                "url": images[0]['url'],
                "width": 1200,
                "height": 675
            }

        # Schema-specific fields
        if schema_type == "Article":
            base_schema["articleSection"] = category
            base_schema["keywords"] = article_data.get('tags', '')

        elif schema_type == "NewsArticle":
            base_schema["articleSection"] = category
            base_schema["dateline"] = "India"
            base_schema["keywords"] = article_data.get('tags', '')

        elif schema_type == "FAQPage":
            base_schema["mainEntity"] = self._generate_faq_schema(article_data.get('content', ''))

        elif schema_type == "HowTo":
            base_schema["step"] = self._generate_howto_schema(article_data.get('content', ''))

        return json.dumps(base_schema, indent=2)

    def _generate_faq_schema(self, content: str) -> list:
        """Generate FAQPage schema from content"""
        faqs = []

        lines = content.split('\n')
        current_question = None
        current_answer = []

        for line in lines:
            line_stripped = line.strip()

            if line_stripped.startswith('<h3>'):
                if current_question:
                    faqs.append({
                        "@type": "Question",
                        "name": current_question,
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": " ".join(current_answer)
                        }
                    })
                current_question = line_stripped[4:-5]
                current_answer = []
            elif current_question and line_stripped:
                clean = line_stripped.replace('<p>', '').replace('</p>', '')
                if clean:
                    current_answer.append(clean)

        if current_question:
            faqs.append({
                "@type": "Question",
                "name": current_question,
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": " ".join(current_answer)
                }
            })

        return faqs

    def _generate_howto_schema(self, content: str) -> list:
        """Generate HowTo schema from content"""
        steps = []

        lines = content.split('\n')
        for line in lines:
            if '<h3>' in line:
                step_text = line.replace('<h3>', '').replace('</h3>', '')
                steps.append({
                    "@type": "HowToStep",
                    "name": step_text,
                    "text": step_text
                })

        return steps[:10]  # Max 10 steps

    def get_categories(self):
        """Fetch existing categories"""
        try:
            response = requests.get(
                f"{self.api_url}/categories",
                headers=self._get_headers(),
                params={"per_page": 100},
                timeout=10
            )
            if response.status_code == 200:
                cats = response.json()
                return {cat['name']: cat['id'] for cat in cats}
            return {}
        except Exception:
            return {}

    def create_category(self, name):
        """Create new category"""
        try:
            response = requests.post(
                f"{self.api_url}/categories",
                headers=self._get_headers(),
                json={"name": name},
                timeout=10
            )
            if response.status_code == 201:
                return response.json()['id']
            return None
        except Exception:
            return None

    def get_or_create_category(self, category_name):
        """Get existing category or create new"""
        categories = self.get_categories()
        if category_name in categories:
            return categories[category_name]
        cat_id = self.create_category(category_name)
        return cat_id if cat_id else 1

    def get_tags(self):
        """Fetch existing tags"""
        try:
            response = requests.get(
                f"{self.api_url}/tags",
                headers=self._get_headers(),
                params={"per_page": 100},
                timeout=10
            )
            if response.status_code == 200:
                tags = response.json()
                return {tag['name']: tag['id'] for tag in tags}
            return {}
        except Exception:
            return {}

    def create_tag(self, name):
        """Create new tag"""
        try:
            response = requests.post(
                f"{self.api_url}/tags",
                headers=self._get_headers(),
                json={"name": name},
                timeout=10
            )
            if response.status_code == 201:
                return response.json()['id']
            return None
        except Exception:
            return None

    def get_or_create_tags(self, tag_names):
        """Get existing tags or create new ones"""
        if not tag_names:
            return []

        if isinstance(tag_names, str):
            tag_names = [t.strip() for t in tag_names.split(',')]

        existing_tags = self.get_tags()
        tag_ids = []

        for name in tag_names:
            name = name.strip()
            if name in existing_tags:
                tag_ids.append(existing_tags[name])
            else:
                tag_id = self.create_tag(name)
                if tag_id:
                    tag_ids.append(tag_id)

        return tag_ids

    def publish(self, article_data: dict) -> dict:
        """Publish article with complete SEO"""

        # First upload all images to WordPress
        print("  [WP] Uploading images to WordPress media library...")
        article_data = self.upload_article_images(article_data)

        # Format content with SEO structure
        print("  [WP] Formatting content...")
        formatted_content = self.format_content(article_data)
        if not formatted_content:
            return {"success": False, "error": "Content formatting failed - empty result"}

        # Get SEO meta
        print("  [WP] Generating SEO meta...")
        seo_meta = self.format_seo_meta(article_data)
        if not seo_meta or not isinstance(seo_meta, dict):
            return {"success": False, "error": "SEO meta generation failed"}

        # Prepare post data
        seo_slug = seo_meta.get('slug', 'default-slug')
        seo_desc = seo_meta.get('description', '')

        post_data = {
            "title": article_data.get('title', 'Untitled'),
            "content": formatted_content,
            "slug": seo_slug,
            "status": "publish",
            "author": 1,
            "comment_status": "open",
            "ping_status": "open",
            "excerpt": (article_data.get('meta_desc') or seo_desc)[:100] if seo_desc else '',
            # Yoast + RankMath SEO meta
            "meta": {
                "_yoast_wpseo_title": seo_meta['title'],
                "_yoast_wpseo_metadesc": seo_meta['description'],
                "_yoast_wpseo_focuskw": article_data.get('primary_keyword', ''),
                "_rank_math_title": seo_meta['title'],
                "_rank_math_description": seo_meta['description'],
            },
        }

        try:
            # Handle categories
            if 'category' in article_data:
                cat_id = self.get_or_create_category(article_data['category'])
                post_data["categories"] = [cat_id]

            # Handle tags - add theme tags + platform tags
            all_tags = []
            if 'tags' in article_data:
                all_tags.extend(article_data['tags'])

            # Add theme-specific tag (only ONE per post, randomly picked)
            import random
            theme_tag = random.choice(['featured', 'trending', 'picks'])
            all_tags.append(theme_tag)

            # Add platform-specific tag based on category
            category = article_data.get('category', '').lower()
            if 'windows' in category:
                all_tags.append('windows')
            elif 'android' in category:
                all_tags.append('android')
            elif 'ios' in category or 'iphone' in category or 'apple' in category:
                all_tags.append('ios')
            elif 'linux' in category:
                all_tags.append('linux')

            if all_tags:
                tag_ids = self.get_or_create_tags(all_tags)
                post_data["tags"] = tag_ids
                print(f"  [WP] Added tags: {all_tags}")

            # Set featured image (first uploaded image)
            images = article_data.get('images', [])
            if images and images[0].get('wordpress_id'):
                post_data["featured_media"] = images[0]['wordpress_id']
                print(f"  [WP] Setting featured image: {images[0].get('wordpress_id')}")

            # Make API call
            response = requests.post(
                f"{self.api_url}/posts",
                headers=self._get_headers(),
                json=post_data,
                timeout=30
            )

            if response.status_code == 201:
                result = response.json()
                return {
                    "success": True,
                    "post_id": result['id'],
                    "url": result['link'],
                    "slug": result['slug']
                }
            else:
                return {
                    "success": False,
                    "error": f"HTTP {response.status_code}: {response.text[:200]}"
                }

        except Exception as e:
            return {"success": False, "error": str(e)}


def test_publisher():
    """Test the publisher"""
    from dotenv import load_dotenv
    import os

    load_dotenv()

    config = {
        "url": os.getenv("WP_URL", "https://systemupdate.in"),
        "username": os.getenv("WP_USERNAME", ""),
        "application_password": os.getenv("WP_APP_PASSWORD", "")
    }

    publisher = WordPressPublisher(config)

    print("Testing WordPress connection...")
    result = publisher.test_connection()
    print(f"Connection: {result}")

    # Test schema generation
    test_data = {
        "title": "Windows 11 May 2026 Update",
        "primary_keyword": "Windows 11 May 2026 Update",
        "meta_desc": "Complete guide to Windows 11 May 2026 update with new features and security fixes.",
        "tags": ["Windows 11", "Microsoft", "Update", "Security"],
        "category": "Windows Updates",
        "content": """
## Windows 11 May 2026 Update

Here's everything you need to know about this update.

### What's New

New features and improvements.

### How to Install

Step-by-step installation guide.

### FAQ

#### Question 1?

Answer here.
""",
        "images": []
    }

    print("\nTesting SEO meta...")
    seo = publisher.format_seo_meta(test_data)
    print(f"SEO Title: {seo['title']}")
    print(f"Meta Desc: {seo['description']}")
    print(f"Slug: {seo['slug']}")

    print("\nTesting Schema...")
    schema = publisher.generate_schema_markup(test_data, "Article")
    print(f"Schema Type: Article")
    print(f"Schema Length: {len(schema)} chars")


if __name__ == "__main__":
    test_publisher()