#!/usr/bin/env python3
"""
WordPress REST API Publisher
Handles authentication and posting to WordPress
"""

import base64
import json
import requests
from datetime import datetime


class WordPressPublisher:
    def __init__(self, config):
        self.url = config['url'].rstrip('/')
        self.username = config.get('username', '')
        self.app_password = config.get('application_password', '')
        self.api_url = f"{self.url}/wp-json/wp/v2"

    def _get_auth_header(self):
        """Generate Basic auth header for WordPress"""
        credentials = f"{self.username}:{self.app_password}"
        encoded = base64.b64encode(credentials.encode()).decode()
        return f"Basic {encoded}"

    def _get_headers(self):
        """Get HTTP headers for API requests"""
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
                return {
                    "success": False,
                    "error": f"HTTP {response.status_code}: {response.text}"
                }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def get_categories(self):
        """Fetch existing categories from WordPress"""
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
        """Create a new category"""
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
        """Get existing category or create new one"""
        categories = self.get_categories()
        if category_name in categories:
            return categories[category_name]

        cat_id = self.create_category(category_name)
        return cat_id if cat_id else 1  # Default to uncategorized

    def get_tags(self):
        """Fetch existing tags from WordPress"""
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
        """Create a new tag"""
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
        existing_tags = self.get_tags()
        tag_ids = []

        for name in tag_names:
            if name in existing_tags:
                tag_ids.append(existing_tags[name])
            else:
                tag_id = self.create_tag(name)
                if tag_id:
                    tag_ids.append(tag_id)

        return tag_ids

    def publish(self, article_data):
        """Publish article to WordPress"""

        # Prepare post data
        post_data = {
            "title": article_data.get('title', 'Untitled'),
            "content": article_data['content'],
            "slug": article_data['slug'],
            "status": "publish",
            "author": 1,  # Default to admin
            "comment_status": "open",
            "ping_status": "open",
        }

        # Add excerpt if available
        if 'meta_desc' in article_data:
            post_data["excerpt"] = article_data['meta_desc']

        # Add featured media if provided
        if 'featured_image' in article_data:
            post_data["featured_media"] = article_data['featured_image']

        try:
            # Handle categories
            if 'category' in article_data:
                cat_id = self.get_or_create_category(article_data['category'])
                post_data["categories"] = [cat_id]

            # Handle tags
            if 'tags' in article_data and article_data['tags']:
                tag_ids = self.get_or_create_tags(article_data['tags'])
                post_data["tags"] = tag_ids

            # Make the API call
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
                    "error": f"HTTP {response.status_code}: {response.text}"
                }

        except requests.exceptions.Timeout:
            return {
                "success": False,
                "error": "Request timed out. WordPress might be slow or unreachable."
            }
        except requests.exceptions.ConnectionError:
            return {
                "success": False,
                "error": "Could not connect to WordPress. Check URL and network."
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def update_post(self, post_id, article_data):
        """Update existing post"""
        post_data = {
            "title": article_data.get('title', ''),
            "content": article_data['content'],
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
                return {
                    "success": False,
                    "error": f"HTTP {response.status_code}: {response.text}"
                }

        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def delete_post(self, post_id):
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
                return {
                    "success": False,
                    "error": f"HTTP {response.status_code}"
                }
        except Exception as e:
            return {"success": False, "error": str(e)}


# Standalone test function
def test_publisher():
    from dotenv import load_dotenv
    load_dotenv()

    config = {
        "url": "https://systemupdate.in",
        "username": os.getenv("WP_USERNAME", "test"),
        "application_password": os.getenv("WP_APP_PASSWORD", "test")
    }

    publisher = WordPressPublisher(config)

    print("Testing connection...")
    result = publisher.test_connection()
    print(f"Connection test: {result}")

    if result['success']:
        print("\nFetching categories...")
        cats = publisher.get_categories()
        print(f"Categories: {list(cats.keys())}")


if __name__ == "__main__":
    test_publisher()