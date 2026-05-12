#!/usr/bin/env python3
"""
WordPress Publisher - Formats and publishes SEO-optimized posts
With proper heading hierarchy, FAQ accordion, and meta tags
"""

import base64
import json
import requests
from datetime import datetime


class WordPressPublisher:
    """WordPress REST API Publisher with SEO formatting"""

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
                    "user": user_data['name'],
                    "roles": user_data['roles']
                }
            else:
                return {"success": False, "error": f"HTTP {response.status_code}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def format_content(self, article_data: dict) -> str:
        """
        Format article content with proper SEO structure:
        - H1, H2, H3 hierarchy
        - FAQ in accordion format
        - Proper paragraph formatting
        """

        content = article_data.get('content', '')

        # Format the content with WordPress-compatible HTML
        formatted = self._format_headings(content)
        formatted = self._convert_to_html(formatted)
        formatted = self._wrap_faq_accordion(formatted)

        return formatted

    def _format_headings(self, content: str) -> str:
        """Ensure proper heading hierarchy"""

        lines = content.split('\n')
        result = []

        for line in lines:
            stripped = line.strip()

            # H1 - Article title (only first one)
            if stripped.startswith('## ') and not any(r.startswith('# ') for r in result):
                result.append(f"<h1>{stripped[3:]}</h1>")
            # H2
            elif stripped.startswith('### '):
                result.append(f"<h2>{stripped[4:]}</h2>")
            # H3
            elif stripped.startswith('#### '):
                result.append(f"<h3>{stripped[5:]}</h3>")
            # H4
            elif stripped.startswith('##### '):
                result.append(f"<h4>{stripped[6:]}</h4>")
            # Regular content
            elif stripped:
                result.append(stripped)
            else:
                result.append('')

        return '\n\n'.join(result)

    def _convert_to_html(self, content: str) -> str:
        """Convert markdown-like formatting to HTML"""

        lines = content.split('\n')
        result = []

        in_list = False
        in_paragraph = False

        for i, line in enumerate(lines):
            # Skip if already HTML tag
            if line.startswith('<h') or line.startswith('<'):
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

            # Bold text
            if stripped.startswith('**') and stripped.endswith('**'):
                text = stripped[2:-2]
                result.append(f'<strong>{text}</strong>')
                continue

            # Inline formatting
            line = stripped

            # Bold: **text**
            import re
            line = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', line)

            # Italic: *text*
            line = re.sub(r'\*(.+?)\*', r'<em>\1</em>', line)

            # Code: `code`
            line = re.sub(r'`(.+?)`', r'<code>\1</code>', line)

            # Unordered list items
            if line.startswith('- ') or line.startswith('* '):
                if not in_list:
                    result.append('<ul>')
                    in_list = True
                result.append(f'<li>{line[2:]}</li>')
            # Ordered list items
            elif line[0].isdigit() and '.' in line[:3]:
                if not in_list:
                    result.append('<ol>')
                    in_list = True
                result.append(f'<li>{line[line.find(".")+2:]}</li>')
            # Close list if we hit a paragraph
            elif in_list:
                result.append('</ul>')
                in_list = False
                result.append(f'<p>{line}</p>')
                in_paragraph = True
            # Regular paragraph
            else:
                if not in_paragraph:
                    result.append('<p>')
                    in_paragraph = True
                result.append(line)

        # Close any open tags
        if in_list:
            result.append('</ul>')
        if in_paragraph:
            result.append('</p>')

        return '\n'.join(result)

    def _wrap_faq_accordion(self, content: str) -> str:
        """Wrap FAQ section in accordion HTML"""

        # Check if FAQ section exists
        if '### Frequently Asked Questions' not in content:
            return content

        # Add accordion styling
        accordion_header = """
<style>
.faq-accordion {
    margin: 30px 0;
}
.faq-item {
    border: 1px solid #e0e0e0;
    border-radius: 8px;
    margin-bottom: 10px;
    overflow: hidden;
}
.faq-question {
    background: #f8f9fa;
    padding: 15px 20px;
    cursor: pointer;
    font-weight: 600;
    display: flex;
    justify-content: space-between;
    align-items: center;
    transition: background 0.3s;
}
.faq-question:hover {
    background: #e9ecef;
}
.faq-question::after {
    content: '+';
    font-size: 20px;
    color: #666;
}
.faq-item.active .faq-question::after {
    content: '-';
}
.faq-answer {
    padding: 0 20px;
    max-height: 0;
    overflow: hidden;
    transition: max-height 0.3s, padding 0.3s;
}
.faq-item.active .faq-answer {
    padding: 15px 20px;
    max-height: 500px;
}
</style>
<script>
document.querySelectorAll('.faq-question').forEach(item => {
    item.addEventListener('click', () => {
        item.parentElement.classList.toggle('active');
    });
});
</script>
"""

        # Split content to find FAQ section
        parts = content.split('### Frequently Asked Questions')

        if len(parts) < 2:
            return accordion_header + content

        before_faq = parts[0]
        faq_content = '### Frequently Asked Questions' + parts[1]

        # Parse FAQ questions and answers
        faq_html = '<div class="faq-accordion">'

        lines = faq_content.split('\n')
        current_question = None
        current_answer = []
        in_answer = False

        for line in lines:
            line_stripped = line.strip()

            # Skip the FAQ header
            if '### Frequently Asked Questions' in line:
                continue

            # H3 question
            if line_stripped.startswith('<h3>') and line_stripped.endswith('</h3>'):
                # Save previous Q&A
                if current_question:
                    faq_html += f'''
<div class="faq-item">
    <div class="faq-question">{current_question}</div>
    <div class="faq-answer"><p>{" ".join(current_answer)}</p></div>
</div>'''

                current_question = line_stripped[4:-5]  # Remove <h3> and </h3>
                current_answer = []
                in_answer = True
            elif in_answer and line_stripped:
                # Clean HTML and add to answer
                clean_line = line_stripped
                if not clean_line.startswith('<'):
                    current_answer.append(clean_line)
                else:
                    current_answer.append(clean_line)

        # Close last FAQ item
        if current_question:
            faq_html += f'''
<div class="faq-item">
    <div class="faq-question">{current_question}</div>
    <div class="faq-answer"><p>{" ".join(current_answer)}</p></div>
</div>'''

        faq_html += '</div>'

        return before_faq + faq_html

    def format_seo_meta(self, article_data: dict) -> dict:
        """Format SEO meta data"""

        meta = {
            'title': article_data.get('meta_title', article_data.get('title', ''))[:60],
            'description': article_data.get('meta_desc', '')[:155],
            'keywords': article_data.get('tags', ''),
            'og_title': article_data.get('title', '')[:60],
            'og_description': article_data.get('meta_desc', '')[:155],
        }

        return meta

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
        """Publish article to WordPress with SEO formatting"""

        # Format content with proper headings and FAQ accordion
        formatted_content = self.format_content(article_data)

        # Get SEO meta
        seo_meta = self.format_seo_meta(article_data)

        post_data = {
            "title": article_data.get('title', 'Untitled'),
            "content": formatted_content,
            "slug": article_data.get('slug', ''),
            "status": "publish",
            "author": 1,
            "comment_status": "open",
            "ping_status": "open",
            "meta": {
                "_yoast_wpseo_title": seo_meta['title'],
                "_yoast_wpseo_metadesc": seo_meta['description'],
                "_yoast_wpseo_focuskw": article_data.get('primary_keyword', ''),
            }
        }

        # Add excerpt with meta description
        if seo_meta.get('description'):
            post_data["excerpt"] = f'<p>{seo_meta["description"]}</p>'

        try:
            # Handle categories
            if 'category' in article_data:
                cat_id = self.get_or_create_category(article_data['category'])
                post_data["categories"] = [cat_id]

            # Handle tags
            if 'tags' in article_data and article_data['tags']:
                if isinstance(article_data['tags'], str):
                    tag_names = [t.strip() for t in article_data['tags'].split(',')]
                else:
                    tag_names = article_data['tags']
                tag_ids = self.get_or_create_tags(tag_names)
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

        except requests.exceptions.Timeout:
            return {"success": False, "error": "Request timed out"}
        except requests.exceptions.ConnectionError:
            return {"success": False, "error": "Connection failed"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def update_post(self, post_id: int, article_data: dict) -> dict:
        """Update existing post"""
        formatted_content = self.format_content(article_data)

        post_data = {
            "title": article_data.get('title', ''),
            "content": formatted_content,
            "status": "publish"
        }

        try:
            response = requests.post(
                f"{self.api_url}/posts/{post_id}",
                headers=self._get_headers(),
                json=post_data,
                timeout=30
            )

            if response.status_code == 200:
                return {
                    "success": True,
                    "post_id": post_id,
                    "url": response.json()['link']
                }
            else:
                return {"success": False, "error": f"HTTP {response.status_code}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def delete_post(self, post_id: int) -> dict:
        """Delete a post"""
        try:
            response = requests.delete(
                f"{self.api_url}/posts/{post_id}",
                headers=self._get_headers(),
                params={"force": True},
                timeout=10
            )
            if response.status_code == 200:
                return {"success": True}
            else:
                return {"success": False, "error": f"HTTP {response.status_code}"}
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

    if result['success']:
        print("\nFetching categories...")
        cats = publisher.get_categories()
        print(f"Categories: {list(cats.keys())[:10]}")


if __name__ == "__main__":
    test_publisher()