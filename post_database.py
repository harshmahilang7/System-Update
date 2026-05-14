#!/usr/bin/env python3
"""
Post Database - SQLite database for tracking unique posts
Prevents duplicate posts and tracks publication history
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path


class PostDatabase:
    """SQLite database for post management"""

    def __init__(self, db_path="posts.db"):
        self.db_path = db_path
        self._init_database()

    def _init_database(self):
        """Initialize database tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT UNIQUE NOT NULL,
                slug TEXT UNIQUE NOT NULL,
                primary_keyword TEXT NOT NULL,
                category TEXT,
                word_count INTEGER,
                seo_score INTEGER,
                eeat_score INTEGER,
                status TEXT DEFAULT 'draft',
                wordpress_id INTEGER,
                wordpress_url TEXT,
                source TEXT DEFAULT 'ai',
                platform TEXT,
                research_data TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                published_at TEXT,
                updated_at TEXT
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS keywords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                keyword TEXT UNIQUE NOT NULL,
                search_count INTEGER DEFAULT 0,
                last_used TEXT,
                category TEXT
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                wordpress_id INTEGER,
                post_count INTEGER DEFAULT 0
            )
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_posts_title ON posts(title)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_posts_keyword ON posts(primary_keyword)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_posts_slug ON posts(slug)
        """)

        conn.commit()
        conn.close()

    def post_exists(self, title=None, slug=None, keyword=None) -> bool:
        """Check if post already exists - exact or very similar match"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        query = "SELECT COUNT(*) FROM posts WHERE 1=1"
        params = []

        if title:
            # Exact title match
            query += " AND title = ?"
            params.append(title)
        if slug:
            # Slug match
            query += " OR slug LIKE ?"
            params.append(f"%{slug[:20]}%")
        if keyword:
            # Check for similar keywords (first 3 words)
            key_words = keyword.split()[:3]
            if key_words:
                key_pattern = '%' + ' '.join(key_words) + '%'
                query += " OR title LIKE ? OR primary_keyword LIKE ?"
                params.extend([key_pattern, key_pattern])

        cursor.execute(query, params)
        count = cursor.fetchone()[0]
        conn.close()

        return count > 0

    def check_similar_post(self, title: str) -> dict:
        """Check for similar/related post - needs 2+ matching key words"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Extract important words (skip short/common words)
        stop_words = {'windows', 'microsoft', 'google', 'apple', 'new', 'update', '2026', '2025', 'features', 'beta', 'mode', 'pc', 'rog', 'ally', 'year'}
        words = title.lower().split()
        key_words = [w for w in words if len(w) > 3 and w.lower() not in stop_words][:5]

        if len(key_words) >= 2:
            # Need at least 2 important words to match
            for word in key_words:
                search_term = f'%{word}%'
                cursor.execute("""
                    SELECT id, title, slug, status, wordpress_url
                    FROM posts
                    WHERE title LIKE ? OR primary_keyword LIKE ?
                """, (search_term, search_term))

                matches = cursor.fetchall()
                # Check if match has at least 2 of our key words
                for row in matches:
                    match_title = row[1].lower()
                    matching_words = sum(1 for w in key_words if w in match_title)
                    if matching_words >= 2:
                        conn.close()
                        return {
                            'id': row[0],
                            'title': row[1],
                            'slug': row[2],
                            'status': row[3],
                            'url': row[4]
                        }

        conn.close()
        return None

    def get_unique_topics(self, keywords: list, limit: int = 5) -> list:
        """Get topics that haven't been posted yet"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Get existing keywords
        cursor.execute("SELECT primary_keyword FROM posts")
        existing = set(row[0].lower() for row in cursor.fetchall())

        # Filter out duplicates
        unique = []
        for kw in keywords:
            if kw.lower() not in existing:
                unique.append(kw)

            if len(unique) >= limit:
                break

        conn.close()
        return unique

    def add_post(self, post_data: dict) -> int:
        """Add new post to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO posts (
                    title, slug, primary_keyword, category, word_count,
                    seo_score, eeat_score, status, source, platform,
                    research_data, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                post_data.get('title'),
                post_data.get('slug'),
                post_data.get('primary_keyword'),
                post_data.get('category'),
                post_data.get('word_count'),
                post_data.get('seo_score'),
                post_data.get('eeat_score'),
                post_data.get('status', 'draft'),
                post_data.get('source', 'ai'),
                post_data.get('platform'),
                json.dumps(post_data.get('research_data', {})),
                datetime.now().isoformat()
            ))

            post_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return post_id

        except sqlite3.IntegrityError:
            conn.close()
            return -1  # Post already exists

    def update_post(self, post_id: int, update_data: dict):
        """Update post with WordPress details"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        updates = []
        params = []

        if 'wordpress_id' in update_data:
            updates.append("wordpress_id = ?")
            params.append(update_data['wordpress_id'])
        if 'wordpress_url' in update_data:
            updates.append("wordpress_url = ?")
            params.append(update_data['wordpress_url'])
        if 'status' in update_data:
            updates.append("status = ?")
            params.append(update_data['status'])
            if update_data['status'] == 'published':
                updates.append("published_at = ?")
                params.append(datetime.now().isoformat())

        updates.append("updated_at = ?")
        params.append(datetime.now().isoformat())
        params.append(post_id)

        query = f"UPDATE posts SET {', '.join(updates)} WHERE id = ?"
        cursor.execute(query, params)
        conn.commit()
        conn.close()

    def get_all_posts(self, limit: int = 100) -> list:
        """Get all posts from database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, title, slug, primary_keyword, category, status,
                   wordpress_url, word_count, seo_score, published_at
            FROM posts
            ORDER BY created_at DESC
            LIMIT ?
        """, (limit,))

        columns = [desc[0] for desc in cursor.description]
        rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
        conn.close()

        return rows

    def get_post_by_keyword(self, keyword: str) -> dict:
        """Get post by keyword"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM posts WHERE primary_keyword = ? OR title LIKE ?
        """, (keyword, f"%{keyword}%"))

        columns = [desc[0] for desc in cursor.description]
        row = cursor.fetchone()
        conn.close()

        return dict(zip(columns, row)) if row else None

    def add_keyword(self, keyword: str, category: str = None):
        """Track keyword usage"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO keywords (keyword, search_count, last_used, category)
            VALUES (?, 1, ?, ?)
            ON CONFLICT(keyword) DO UPDATE SET
                search_count = search_count + 1,
                last_used = ?
        """, (keyword, datetime.now().isoformat(), category, datetime.now().isoformat()))

        conn.commit()
        conn.close()

    def add_category(self, name: str, wordpress_id: int = None):
        """Add or update category"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO categories (name, wordpress_id, post_count)
            VALUES (?, ?, 1)
            ON CONFLICT(name) DO UPDATE SET
                wordpress_id = COALESCE(?, wordpress_id),
                post_count = post_count + 1
        """, (name, wordpress_id, wordpress_id))

        conn.commit()
        conn.close()

    def get_stats(self) -> dict:
        """Get database statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        stats = {}

        cursor.execute("SELECT COUNT(*) FROM posts")
        stats['total_posts'] = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM posts WHERE status = 'published'")
        stats['published'] = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM posts WHERE status = 'draft'")
        stats['drafts'] = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM keywords")
        stats['keywords_tracked'] = cursor.fetchone()[0]

        cursor.execute("""
            SELECT category, COUNT(*) as count
            FROM posts
            GROUP BY category
            ORDER BY count DESC
            LIMIT 5
        """)
        stats['top_categories'] = cursor.fetchall()

        conn.close()
        return stats

    def search_posts(self, query: str) -> list:
        """Search posts by title or keyword"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM posts
            WHERE title LIKE ? OR primary_keyword LIKE ? OR slug LIKE ?
            ORDER BY created_at DESC
        """, (f"%{query}%", f"%{query}%", f"%{query}%"))

        columns = [desc[0] for desc in cursor.description]
        rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
        conn.close()

        return rows


def init_database():
    """Initialize and show database status"""
    db = PostDatabase()
    stats = db.get_stats()

    print("=" * 50)
    print("  POST DATABASE STATUS")
    print("=" * 50)
    print(f"  Total Posts: {stats['total_posts']}")
    print(f"  Published: {stats['published']}")
    print(f"  Drafts: {stats['drafts']}")
    print(f"  Keywords: {stats['keywords_tracked']}")
    print("\n  Top Categories:")
    for cat, count in stats['top_categories']:
        print(f"    - {cat}: {count}")
    print("=" * 50)

    return db


if __name__ == "__main__":
    init_database()