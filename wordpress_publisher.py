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
                print(f"  [WP] Upload error: {response.status_code} - {response.text[:100]}")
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
            if not file_path or not os.path.exists(file_path):
                print(f"  [WP] Skipping image {i+1}: file not found")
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
        """Ensure proper heading hierarchy (H1, H2, H3 only)"""

        lines = content.split('\n')
        result = []
        h1_count = 0

        for line in lines:
            stripped = line.strip()

            # H1 - Only first occurrence (article title)
            if stripped.startswith('## ') and h1_count == 0:
                result.append(f"<h1>{stripped[3:]}</h1>")
                h1_count += 1
            # H2 - Main sections
            elif stripped.startswith('### '):
                result.append(f"<h2>{stripped[4:]}</h2>")
            # H3 - Sub-sections
            elif stripped.startswith('#### '):
                result.append(f"<h3>{stripped[5:]}</h3>")
            # H4 - Convert to bold (not valid in SEO)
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

        # Place remaining images randomly after different H2 sections
        if len(images) > 1:
            # Shuffle images for random placement
            remaining_images = images[1:]
            random.shuffle(remaining_images)

            # Find all H2 sections (we'll place one image after each)
            h2_sections = re.finditer(r'<h2>.*?</h2>', content, re.DOTALL)

            h2_positions_updated = [m.start() for m in re.finditer(r'<h2>', content)]

            for idx, img in enumerate(remaining_images[:3]):  # Max 3 feature images
                img_html = f'''
<figure class="content-image">
    <img src="{img.get('url', '')}" alt="{img.get('alt_text', topic)}" loading="lazy" />
</figure>'''

                # Find a position after an H2 that's not too close to another image
                if h2_positions_updated and idx < len(h2_positions_updated):
                    h2_pos = h2_positions_updated[idx]
                    # Find the end of this H2 section
                    section_end = content.find('</h2>', h2_pos)
                    if section_end > 0:
                        # Insert after the H2 content
                        content = content[:section_end + 5] + '\n' + img_html + content[section_end + 5:]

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
        """Wrap FAQ section in WordPress-compatible accordion format"""
        import re

        # Check if FAQ section exists
        has_faq_header = '### Frequently Asked Questions' in content
        has_h4_questions = '<h4>' in content

        if not has_faq_header and not has_h4_questions:
            return content

        # Simple WordPress-compatible accordion CSS
        accordion_css = """
<style>
.faq-accordion-wrap {margin: 30px 0;}
.faq-item-wrap {border-bottom: 1px solid #ddd;margin: 0;}
.faq-question-wrap {padding: 18px 20px;background: #f8f9fa;cursor: pointer;font-weight: 600;font-size: 16px;display: flex;justify-content: space-between;align-items: center;}
.faq-question-wrap:hover {background: #e9ecef;}
.faq-question-wrap::after {content: "+";font-size: 24px;font-weight: 400;color: #666;}
.faq-item-wrap.active .faq-question-wrap::after {content: "-";}
.faq-answer-wrap {display: none;padding: 20px;background: #fff;line-height: 1.7;color: #555;}
.faq-item-wrap.active .faq-answer-wrap {display: block;}
</style>
<script>
document.addEventListener('DOMContentLoaded',function(){
document.querySelectorAll('.faq-question-wrap').forEach(function(q){
q.onclick=function(){
var p=q.parentElement;
if(p.classList.contains('active')){
p.classList.remove('active');
}else{
document.querySelectorAll('.faq-item-wrap').forEach(function(i){i.classList.remove('active');});
p.classList.add('active');}}});});
</script>"""

        # Process FAQ content
        faq_html = f'{accordion_css}\n<div class="faq-accordion-wrap">'

        # Find FAQ section start
        if has_faq_header:
            parts = content.split('### Frequently Asked Questions')
            before_faq = parts[0]
            faq_section = parts[1] if len(parts) > 1 else ''
        else:
            before_faq = content
            faq_section = ''

        # Find all H4 questions
        question_pattern = r'<h4>([^<]+)</h4>'
        questions = [(m.start(), m.group(1)) for m in re.finditer(question_pattern, content)]

        if questions:
            faq_html += '\n'
            for idx, (pos, question) in enumerate(questions):
                faq_html += f'<div class="faq-item-wrap">\n<div class="faq-question-wrap">{question}</div>\n'

                # Find answer for this question (text until next H4)
                start = pos
                end = questions[idx + 1][0] if idx + 1 < len(questions) else len(content)
                answer_text = content[start:end]
                # Clean HTML tags for answer
                answer = re.sub(r'<[^>]+>', '', answer_text)
                answer = re.sub(r'\s+', ' ', answer).strip()
                if answer.startswith(question):
                    answer = answer[len(question):].strip()
                answer = answer[:500]  # Limit length

                faq_html += f'<div class="faq-answer-wrap">{answer}</div>\n</div>\n'

        faq_html += '</div>'

        return before_faq + faq_html

    def _add_seo_links(self, content: str, article_data: dict) -> str:
        """Add internal and external SEO links"""

        primary_keyword = article_data.get('primary_keyword', '')
        platform = article_data.get('platform', '')

        # Internal links (placeholder - would link to related posts)
        internal_links = f'''
<div class="related-links">
    <h3>Related Updates</h3>
    <ul>
        <li><a href="/category/{platform}-updates/">More {platform.title()} Updates</a></li>
        <li><a href="/windows-updates/">All Windows Updates</a></li>
    </ul>
</div>'''

        # External authoritative links
        external_links = '''
<div class="sources">
    <h3>Official Sources</h3>
    <ul>
        <li><a href="https://blogs.windows.com/" target="_blank" rel="noopener">Microsoft Windows Blog</a></li>
        <li><a href="https://learn.microsoft.com/en-us/windows/" target="_blank" rel="noopener">Microsoft Docs</a></li>
    </ul>
</div>'''

        # Add before conclusion or at end
        if '### Final Thoughts' in content:
            content = content.replace(
                '### Final Thoughts',
                f'{external_links}\n\n### Final Thoughts'
            )
        else:
            content += f'\n\n{external_links}'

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
        """Create SEO-friendly slug"""
        import re
        slug = keyword.lower()
        # Remove stop words
        stop_words = ['a', 'an', 'the', 'is', 'in', 'at', 'on', 'for', 'to', 'of', 'and', 'or']
        words = slug.split()
        words = [w for w in words if w not in stop_words]
        slug = '-'.join(words)
        # Remove special chars
        slug = re.sub(r'[^\w-]', '', slug)
        # Remove multiple hyphens
        while '--' in slug:
            slug = slug.replace('--', '-')
        return slug[:50]

    def generate_schema_markup(self, article_data: dict, schema_type: str = "Article") -> str:
        """
        Generate Schema.org JSON-LD markup
        Types: Article, HowTo, FAQPage, NewsArticle, TechArticle
        """

        primary_keyword = article_data.get('primary_keyword', '')
        title = article_data.get('title', '')
        meta_desc = article_data.get('meta_desc', '')[:200]
        author = article_data.get('author', 'Harsh Mahilang')
        category = article_data.get('category', 'Tech Updates')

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
        formatted_content = self.format_content(article_data)

        # Add schema markup
        schema_type = article_data.get('schema_type', 'Article')
        schema_markup = self.generate_schema_markup(article_data, schema_type)

        # Add schema script to content
        schema_script = f'<script type="application/ld+json">{schema_markup}</script>'
        formatted_content = schema_script + formatted_content

        # Get SEO meta
        seo_meta = self.format_seo_meta(article_data)

        # Prepare post data
        post_data = {
            "title": article_data.get('title', 'Untitled'),
            "content": formatted_content,
            "slug": seo_meta['slug'],
            "status": "publish",
            "author": 1,
            "comment_status": "open",
            "ping_status": "open",
            "excerpt": article_data.get('meta_desc', seo_meta['description'])[:100],
            # Yoast SEO meta
            "meta": {
                "_yoast_wpseo_title": seo_meta['title'],
                "_yoast_wpseo_metadesc": seo_meta['description'],
                "_yoast_wpseo_focuskw": article_data.get('primary_keyword', ''),
                "_yoast_wpseo_schema": schema_markup,
            },
            # RankMath compatible
            "rank_math_title": seo_meta['title'],
            "rank_math_description": seo_meta['description'],
        }

        try:
            # Handle categories
            if 'category' in article_data:
                cat_id = self.get_or_create_category(article_data['category'])
                post_data["categories"] = [cat_id]

            # Handle tags
            if 'tags' in article_data:
                tag_ids = self.get_or_create_tags(article_data['tags'])
                post_data["tags"] = tag_ids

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