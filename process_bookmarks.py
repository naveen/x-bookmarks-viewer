#!/usr/bin/env python3
"""Process X bookmarks CSV and generate a categorized HTML file."""

import csv
import re
from datetime import datetime
from collections import defaultdict
from html import escape

# Category definitions with keywords
CATEGORIES = {
    "AI & Machine Learning": [
        "ai", "llm", "gpt", "claude", "chatgpt", "openai", "anthropic", "gemini",
        "machine learning", "deepmind", "transformer", "neural", "model", "agent",
        "cursor", "copilot", "notebooklm", "whisper", "prompt", "embeddings",
        "langchain", "vector", "rag", "alphafold", "protein folding"
    ],
    "Investing & Finance": [
        "invest", "stock", "fund", "portfolio", "vc", "venture", "seed", "series",
        "raise", "million", "billion", "valuation", "aum", "hedge fund", "pe",
        "private equity", "buffett", "berkshire", "klarman", "returns", "compound",
        "dividend", "tax", "capital", "earnings", "dcf", "13f", "sec filing"
    ],
    "Startups & Entrepreneurship": [
        "startup", "founder", "yc", "y combinator", "pitch", "fundraise", "bootstrap",
        "acquisition", "acqui", "smb", "business", "saas", "arr", "revenue", "growth",
        "product market fit", "pmf", "mvp", "launch", "rollup", "exit"
    ],
    "Health & Longevity": [
        "health", "sleep", "fitness", "longevity", "aging", "reverse age", "fasting",
        "creatine", "supplement", "workout", "exercise", "heart", "blood", "diet",
        "weight", "body fat", "bryan johnson", "biohack", "sauna", "steps"
    ],
    "Productivity & Tools": [
        "productivity", "tool", "app", "workflow", "automate", "calendar", "email",
        "notion", "obsidian", "notes", "excel", "sheets", "keyboard", "shortcut",
        "efficiency", "time", "habit", "daily", "routine", "plugin", "extension"
    ],
    "Career & Professional Growth": [
        "career", "job", "hire", "interview", "resume", "salary", "remote", "work",
        "manager", "leadership", "mentor", "advice", "lesson", "learned", "mistake",
        "success", "skill", "practice", "master"
    ],
    "Long Reads & Essays": [
        "essay", "letter", "memo", "annual", "wrote", "writing", "article", "piece",
        "long read", "thread", "deep dive", "analysis", "review", "summary", "book"
    ],
    "Media & Entertainment": [
        "movie", "film", "watch", "netflix", "documentary", "podcast", "episode",
        "music", "jazz", "album", "song", "art", "painting", "cinema", "theater",
        "tv show", "series", "streaming"
    ],
    "Tech Industry & News": [
        "apple", "google", "meta", "microsoft", "amazon", "stripe", "uber", "tesla",
        "elon", "bezos", "zuckerberg", "silicon valley", "tech", "software", "hardware",
        "chip", "semiconductor", "iphone", "android"
    ],
    "Society & Culture": [
        "politics", "culture", "society", "education", "school", "college", "university",
        "family", "parenting", "kids", "children", "generation", "millennial", "boomer",
        "social", "community", "trend"
    ],
    "Design & Creativity": [
        "design", "ui", "ux", "figma", "font", "typography", "color", "visual", "creative",
        "aesthetic", "brutalist", "minimal", "craft", "beautiful", "art"
    ],
    "Humor & Fun": [
        "lol", "funny", "hilarious", "joke", "meme", "laugh", "comedy", "wild"
    ],
    "Images & Visual Content": [],  # Will be detected by lack of text
}

def categorize_bookmark(text, url):
    """Assign a category based on text content."""
    if not text or len(text.strip()) < 10:
        return "Images & Visual Content"

    text_lower = text.lower()

    # Score each category
    scores = defaultdict(int)
    for category, keywords in CATEGORIES.items():
        for keyword in keywords:
            if keyword in text_lower:
                scores[category] += 1

    if scores:
        # Return category with highest score
        return max(scores, key=scores.get)

    return "Other"

def parse_csv(filepath):
    """Parse the CSV file and return bookmarks."""
    bookmarks = []
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            bookmarks.append({
                'id': row['id'],
                'url': row['url'],
                'author': row.get('author', ''),
                'date': row.get('timeISO', ''),
                'text': row.get('text', '')
            })
    return bookmarks

def extract_links(text):
    """Extract any URLs from the tweet text."""
    # Match URLs (simplified pattern)
    url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
    urls = re.findall(url_pattern, text)
    # Also look for shortened or broken URLs
    broken_pattern = r'(?:https?://\s*)?(\w+\.\w+/[\w\-]+)'
    return urls

def format_date(iso_date):
    """Format ISO date to readable format."""
    try:
        dt = datetime.fromisoformat(iso_date.replace('Z', '+00:00'))
        return dt.strftime('%b %d, %Y')
    except:
        return iso_date

def generate_html(categorized_bookmarks, output_path):
    """Generate styled HTML file."""

    # Category colors for visual distinction
    category_colors = {
        "AI & Machine Learning": "#6366f1",
        "Investing & Finance": "#10b981",
        "Startups & Entrepreneurship": "#f59e0b",
        "Health & Longevity": "#ef4444",
        "Productivity & Tools": "#8b5cf6",
        "Career & Professional Growth": "#06b6d4",
        "Long Reads & Essays": "#ec4899",
        "Media & Entertainment": "#f97316",
        "Tech Industry & News": "#3b82f6",
        "Society & Culture": "#14b8a6",
        "Design & Creativity": "#a855f7",
        "Humor & Fun": "#fbbf24",
        "Images & Visual Content": "#64748b",
        "Other": "#71717a",
    }

    html = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>X Bookmarks Archive</title>
    <style>
        :root {
            --bg-primary: #0f0f0f;
            --bg-secondary: #1a1a1a;
            --bg-card: #242424;
            --text-primary: #ffffff;
            --text-secondary: #a0a0a0;
            --border-color: #333;
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: var(--bg-primary);
            color: var(--text-primary);
            line-height: 1.6;
            padding: 2rem;
        }

        .container {
            max-width: 900px;
            margin: 0 auto;
        }

        header {
            text-align: center;
            margin-bottom: 3rem;
            padding-bottom: 2rem;
            border-bottom: 1px solid var(--border-color);
        }

        h1 {
            font-size: 2.5rem;
            margin-bottom: 0.5rem;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .subtitle {
            color: var(--text-secondary);
            font-size: 1.1rem;
        }

        .stats {
            display: flex;
            justify-content: center;
            gap: 2rem;
            margin-top: 1.5rem;
            flex-wrap: wrap;
        }

        .stat {
            text-align: center;
        }

        .stat-value {
            font-size: 1.5rem;
            font-weight: 700;
            color: #667eea;
        }

        .stat-label {
            font-size: 0.875rem;
            color: var(--text-secondary);
        }

        .toc {
            background: var(--bg-secondary);
            padding: 1.5rem;
            border-radius: 12px;
            margin-bottom: 3rem;
        }

        .toc h2 {
            font-size: 1.25rem;
            margin-bottom: 1rem;
            color: var(--text-secondary);
        }

        .toc-list {
            display: flex;
            flex-wrap: wrap;
            gap: 0.75rem;
        }

        .toc-item {
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
            padding: 0.5rem 1rem;
            background: var(--bg-card);
            border-radius: 8px;
            text-decoration: none;
            color: var(--text-primary);
            transition: transform 0.2s, background 0.2s;
        }

        .toc-item:hover {
            transform: translateY(-2px);
            background: #333;
        }

        .toc-count {
            font-size: 0.75rem;
            background: rgba(255,255,255,0.1);
            padding: 0.2rem 0.5rem;
            border-radius: 4px;
        }

        .category {
            margin-bottom: 3rem;
        }

        .category-header {
            display: flex;
            align-items: center;
            gap: 1rem;
            margin-bottom: 1.5rem;
            padding-bottom: 0.75rem;
            border-bottom: 2px solid var(--border-color);
        }

        .category-dot {
            width: 12px;
            height: 12px;
            border-radius: 50%;
            flex-shrink: 0;
        }

        .category-title {
            font-size: 1.5rem;
            font-weight: 600;
        }

        .category-count {
            font-size: 0.875rem;
            color: var(--text-secondary);
            margin-left: auto;
        }

        .bookmark {
            background: var(--bg-card);
            border-radius: 12px;
            padding: 1.25rem;
            margin-bottom: 1rem;
            border: 1px solid var(--border-color);
            transition: border-color 0.2s, transform 0.2s;
        }

        .bookmark:hover {
            border-color: #555;
            transform: translateX(4px);
        }

        .bookmark-meta {
            display: flex;
            align-items: center;
            gap: 0.75rem;
            margin-bottom: 0.75rem;
            font-size: 0.875rem;
            color: var(--text-secondary);
        }

        .bookmark-author {
            color: #667eea;
            font-weight: 500;
        }

        .bookmark-text {
            color: var(--text-primary);
            margin-bottom: 1rem;
            white-space: pre-wrap;
            word-break: break-word;
        }

        .bookmark-links {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
        }

        .bookmark-link {
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            padding: 0.4rem 0.75rem;
            background: rgba(102, 126, 234, 0.15);
            color: #667eea;
            text-decoration: none;
            border-radius: 6px;
            font-size: 0.875rem;
            transition: background 0.2s;
        }

        .bookmark-link:hover {
            background: rgba(102, 126, 234, 0.25);
        }

        .bookmark-link svg {
            width: 14px;
            height: 14px;
        }

        .external-link {
            background: rgba(16, 185, 129, 0.15);
            color: #10b981;
        }

        .external-link:hover {
            background: rgba(16, 185, 129, 0.25);
        }

        footer {
            text-align: center;
            padding-top: 2rem;
            margin-top: 3rem;
            border-top: 1px solid var(--border-color);
            color: var(--text-secondary);
            font-size: 0.875rem;
        }

        @media (max-width: 640px) {
            body {
                padding: 1rem;
            }

            h1 {
                font-size: 1.75rem;
            }

            .stats {
                gap: 1rem;
            }

            .category-header {
                flex-wrap: wrap;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>X Bookmarks Archive</h1>
            <p class="subtitle">Your curated collection, organized by topic</p>
            <div class="stats">
                <div class="stat">
                    <div class="stat-value">TOTAL_COUNT</div>
                    <div class="stat-label">Bookmarks</div>
                </div>
                <div class="stat">
                    <div class="stat-value">CAT_COUNT</div>
                    <div class="stat-label">Categories</div>
                </div>
            </div>
        </header>

        <nav class="toc">
            <h2>Jump to Category</h2>
            <div class="toc-list">
                TOC_ITEMS
            </div>
        </nav>

        CATEGORIES_HTML

        <footer>
            <p>Generated from X bookmarks export</p>
        </footer>
    </div>
</body>
</html>
'''

    # Build TOC
    toc_items = []
    for cat, bookmarks in categorized_bookmarks.items():
        if bookmarks:
            color = category_colors.get(cat, "#71717a")
            slug = cat.lower().replace(' & ', '-').replace(' ', '-')
            toc_items.append(
                f'<a href="#{slug}" class="toc-item">'
                f'<span class="category-dot" style="background: {color}"></span>'
                f'{cat} <span class="toc-count">{len(bookmarks)}</span></a>'
            )

    # Build categories HTML
    categories_html = []
    total_count = 0

    for cat, bookmarks in categorized_bookmarks.items():
        if not bookmarks:
            continue

        total_count += len(bookmarks)
        color = category_colors.get(cat, "#71717a")
        slug = cat.lower().replace(' & ', '-').replace(' ', '-')

        cat_html = f'''
        <section class="category" id="{slug}">
            <div class="category-header">
                <span class="category-dot" style="background: {color}"></span>
                <h2 class="category-title">{cat}</h2>
                <span class="category-count">{len(bookmarks)} bookmarks</span>
            </div>
        '''

        for bm in bookmarks:
            # Extract author from URL
            author_match = re.search(r'x\.com/(\w+)/status', bm['url'])
            author = f"@{author_match.group(1)}" if author_match else ""

            date_str = format_date(bm['date']) if bm['date'] else ""
            text = escape(bm['text']) if bm['text'] else "<em>Image or media content</em>"

            # Extract any external links from the text
            external_links = extract_links(bm['text'])

            links_html = f'''
                <a href="{bm['url']}" target="_blank" rel="noopener" class="bookmark-link">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>
                        <polyline points="15 3 21 3 21 9"/>
                        <line x1="10" y1="14" x2="21" y2="3"/>
                    </svg>
                    View Tweet
                </a>
            '''

            for ext_url in external_links[:2]:  # Limit to 2 external links
                clean_url = ext_url.replace(' ', '')
                display_url = clean_url[:40] + '...' if len(clean_url) > 40 else clean_url
                links_html += f'''
                <a href="{clean_url}" target="_blank" rel="noopener" class="bookmark-link external-link">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"/>
                    </svg>
                    Link
                </a>
                '''

            cat_html += f'''
            <article class="bookmark">
                <div class="bookmark-meta">
                    <span class="bookmark-author">{author}</span>
                    <span>·</span>
                    <span>{date_str}</span>
                </div>
                <div class="bookmark-text">{text}</div>
                <div class="bookmark-links">
                    {links_html}
                </div>
            </article>
            '''

        cat_html += '</section>'
        categories_html.append(cat_html)

    # Replace placeholders
    html = html.replace('TOTAL_COUNT', str(total_count))
    html = html.replace('CAT_COUNT', str(len([c for c in categorized_bookmarks if categorized_bookmarks[c]])))
    html = html.replace('TOC_ITEMS', '\n                '.join(toc_items))
    html = html.replace('CATEGORIES_HTML', '\n'.join(categories_html))

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)

    return total_count

def main():
    import sys
    import os

    # Find the CSV file
    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_files = [f for f in os.listdir(script_dir) if f.endswith('.csv')]

    if not csv_files:
        print("No CSV file found in the bookmarks directory")
        sys.exit(1)

    csv_path = os.path.join(script_dir, csv_files[0])
    output_path = os.path.join(script_dir, 'bookmarks.html')

    print(f"Processing: {csv_path}")

    # Parse bookmarks
    bookmarks = parse_csv(csv_path)
    print(f"Found {len(bookmarks)} bookmarks")

    # Categorize
    categorized = defaultdict(list)
    for bm in bookmarks:
        category = categorize_bookmark(bm['text'], bm['url'])
        categorized[category].append(bm)

    # Sort categories by count (descending) and sort bookmarks by date (newest first)
    sorted_categories = dict(sorted(categorized.items(), key=lambda x: -len(x[1])))
    for cat in sorted_categories:
        sorted_categories[cat].sort(key=lambda x: x['date'], reverse=True)

    # Generate HTML
    total = generate_html(sorted_categories, output_path)

    print(f"\nGenerated: {output_path}")
    print(f"Total bookmarks: {total}")
    print("\nCategory breakdown:")
    for cat, bms in sorted_categories.items():
        if bms:
            print(f"  {cat}: {len(bms)}")

if __name__ == '__main__':
    main()
