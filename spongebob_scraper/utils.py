"""
Utility functions for SpongeBob Wiki Scraper
Handles content cleaning, chunking, and text processing
"""

import re
import hashlib
from typing import List, Dict, Tuple
from bs4 import BeautifulSoup, Tag
import config


def clean_title(title: str) -> str:
    """
    Clean page title by removing Fandom suffixes

    Args:
        title: Raw page title

    Returns:
        Cleaned title
    """
    # Remove common Fandom suffixes
    suffixes = [
        '| Encyclopedia SpongeBobia | Fandom',
        '| SpongeBob SquarePants Wiki | Fandom',
        '| Fandom',
        '- SpongeBob SquarePants Wiki',
    ]

    for suffix in suffixes:
        title = title.replace(suffix, '')

    return title.strip(' |-')


def classify_page_type(url: str, title: str) -> str:
    """
    Classify page type based on URL and title

    Args:
        url: Page URL
        title: Page title

    Returns:
        Page type: 'character', 'episode', 'location', 'transcript', or 'other'
    """
    url_lower = url.lower()
    title_lower = title.lower()

    if '/transcript' in url_lower or 'transcript' in title_lower:
        return 'transcript'
    elif '(character)' in url or '(character)' in title:
        return 'character'
    elif '(episode)' in url or '(episode)' in title or '/episode' in url_lower:
        return 'episode'
    elif '(location)' in url or '(location)' in title or any(
        loc_name.lower().replace("'", '').replace(' ', '_') in url_lower
        for loc_name in ['Krusty Krab', 'Chum Bucket', 'Bikini Bottom', 'Jellyfish Fields']
    ):
        return 'location'
    else:
        return 'other'


def extract_main_content(soup: BeautifulSoup) -> str:
    """
    Extract main article content from Fandom wiki page

    Args:
        soup: BeautifulSoup object of the page

    Returns:
        Cleaned main content text
    """
    # Find the main content div
    content_div = soup.find('div', {'class': 'mw-parser-output'})

    if not content_div:
        # Fallback: try to find article content
        content_div = soup.find('div', {'id': 'content'})

    if not content_div:
        return ""

    # Remove unwanted elements
    unwanted_selectors = [
        'table.infobox',  # Infoboxes (we'll handle separately)
        'div.toc',  # Table of contents
        'div.printfooter',
        'div.catlinks',
        'div#jump-to-nav',
        'div.visualClear',
        'script',
        'style',
        'noscript',
        '.mw-editsection',  # Edit links
        '.reference',  # Reference numbers
        'sup.reference',
        '.navbox',  # Navigation boxes
        '.noprint',
        '.metadata',
        '.sistersitebox',
        'div.thumb',  # Image thumbnails
        'div.gallery',
        '.magnify',
        '#toc',
        '.toctitle',
        '.messagebox',
        'div[class*="banner"]',
        'div[class*="notice"]',
        'aside',  # Sidebars
    ]

    for selector in unwanted_selectors:
        for element in content_div.select(selector):
            element.decompose()

    # Extract text
    text = content_div.get_text(separator='\n', strip=True)

    # Clean up text
    text = clean_text(text)

    return text


def clean_text(text: str) -> str:
    """
    Clean extracted text by removing unwanted patterns

    Args:
        text: Raw text

    Returns:
        Cleaned text
    """
    # Remove reference numbers [1], [2], etc.
    text = re.sub(r'\[\d+\]', '', text)

    # Remove edit links
    text = re.sub(r'\[edit\]', '', text, flags=re.IGNORECASE)

    # Remove multiple spaces
    text = re.sub(r' +', ' ', text)

    # Remove multiple newlines (keep max 2)
    text = re.sub(r'\n{3,}', '\n\n', text)

    # Remove common Fandom UI text
    ui_patterns = [
        r'Sign In\s+Register',
        r'Sign In\s+Don\'t have an account\?',
        r'Advertisement',
        r'ADVERTISEMENT',
        r'Explore properties',
        r'Fandom\s+Gamepedia',
        r'Follow on IG\s+Newsletter',
        r'Community content is available under.*?unless otherwise noted\.',
        r'Take your favorite fandoms with you and never miss a beat\.',
        r'Trending pages',
        r'All items \(\d+\)',
    ]

    for pattern in ui_patterns:
        text = re.sub(pattern, '', text, flags=re.IGNORECASE)

    # Clean up whitespace again after removals
    text = re.sub(r' +', ' ', text)
    text = re.sub(r'\n +', '\n', text)
    text = re.sub(r' +\n', '\n', text)
    text = re.sub(r'\n{3,}', '\n\n', text)

    return text.strip()


def chunk_text(text: str, chunk_size: int = config.CHUNK_SIZE_CHARS,
               overlap: int = config.OVERLAP_CHARS) -> List[str]:
    """
    Split text into overlapping chunks

    Args:
        text: Text to chunk
        chunk_size: Target chunk size in characters
        overlap: Overlap size in characters

    Returns:
        List of text chunks
    """
    if len(text) < config.MIN_CHUNK_SIZE:
        return []

    chunks = []

    # Split into paragraphs first
    paragraphs = text.split('\n\n')

    current_chunk = ""

    for para in paragraphs:
        para = para.strip()
        if not para:
            continue

        # If adding this paragraph would exceed chunk size
        if len(current_chunk) + len(para) > chunk_size and current_chunk:
            # Save current chunk
            chunks.append(current_chunk.strip())

            # Start new chunk with overlap
            # Take last overlap characters from previous chunk
            overlap_text = current_chunk[-overlap:] if len(current_chunk) > overlap else current_chunk
            current_chunk = overlap_text + "\n\n" + para
        else:
            # Add paragraph to current chunk
            if current_chunk:
                current_chunk += "\n\n" + para
            else:
                current_chunk = para

    # Add the last chunk
    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    # If any chunk is too large, split by sentences
    final_chunks = []
    for chunk in chunks:
        if len(chunk) <= chunk_size:
            final_chunks.append(chunk)
        else:
            # Split large chunk by sentences
            sentence_chunks = split_by_sentences(chunk, chunk_size, overlap)
            final_chunks.extend(sentence_chunks)

    # Filter out chunks that are too small
    final_chunks = [c for c in final_chunks if len(c) >= config.MIN_CHUNK_SIZE]

    return final_chunks


def split_by_sentences(text: str, chunk_size: int, overlap: int) -> List[str]:
    """
    Split text by sentences when paragraphs are too large

    Args:
        text: Text to split
        chunk_size: Target chunk size
        overlap: Overlap size

    Returns:
        List of chunks
    """
    # Simple sentence splitting (can be improved with NLTK)
    sentences = re.split(r'(?<=[.!?])\s+', text)

    chunks = []
    current_chunk = ""

    for sentence in sentences:
        if len(current_chunk) + len(sentence) > chunk_size and current_chunk:
            chunks.append(current_chunk.strip())
            # Start new chunk with overlap
            overlap_text = current_chunk[-overlap:] if len(current_chunk) > overlap else current_chunk
            current_chunk = overlap_text + " " + sentence
        else:
            if current_chunk:
                current_chunk += " " + sentence
            else:
                current_chunk = sentence

    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks


def detect_characters(text: str) -> List[str]:
    """
    Detect character mentions in text

    Args:
        text: Text to analyze

    Returns:
        List of character names found
    """
    found_characters = []

    for character in config.CHARACTER_NAMES:
        # Case-insensitive search with word boundaries
        if re.search(r'\b' + re.escape(character) + r'\b', text, re.IGNORECASE):
            found_characters.append(character)

    return found_characters


def generate_chunk_id(url: str, chunk_index: int) -> str:
    """
    Generate unique ID for a chunk

    Args:
        url: Source URL
        chunk_index: Index of chunk

    Returns:
        Unique hash ID
    """
    content = f"{url}_{chunk_index}"
    return hashlib.md5(content.encode()).hexdigest()


def create_chunk_metadata(url: str, title: str, page_type: str,
                          chunk_text: str, chunk_index: int,
                          total_chunks: int) -> Dict:
    """
    Create metadata dict for a chunk

    Args:
        url: Source URL
        title: Page title
        page_type: Type of page
        chunk_text: The chunk text
        chunk_index: Index of this chunk
        total_chunks: Total number of chunks for this page

    Returns:
        Metadata dictionary
    """
    characters = detect_characters(chunk_text)
    chunk_id = generate_chunk_id(url, chunk_index)

    # Create preview (first 200 chars)
    preview = chunk_text[:200] + "..." if len(chunk_text) > 200 else chunk_text

    return {
        "id": chunk_id,
        "metadata": {
            "source_url": url,
            "page_title": title,
            "page_type": page_type,
            "chunk_index": chunk_index,
            "total_chunks": total_chunks,
            "characters_mentioned": characters,
            "text": chunk_text,
            "text_preview": preview,
        }
    }


def should_include_url(url: str) -> bool:
    """
    Check if URL should be included based on patterns

    Args:
        url: URL to check

    Returns:
        True if URL should be included
    """
    # Check exclude patterns first
    for pattern in config.EXCLUDE_PATTERNS:
        if re.search(pattern, url):
            return False

    # Check if it's a wiki page
    if '/wiki/' not in url:
        return False

    # Check if it's from the right domain
    if not url.startswith(config.BASE_URL):
        return False

    return True


def normalize_url(url: str) -> str:
    """
    Normalize URL by removing fragments and query params

    Args:
        url: URL to normalize

    Returns:
        Normalized URL
    """
    # Remove fragment
    if '#' in url:
        url = url.split('#')[0]

    # Remove query params for certain patterns
    if '?' in url:
        base_url, query = url.split('?', 1)
        # Only keep the base URL, drop query params
        url = base_url

    return url


def extract_links(soup: BeautifulSoup, base_url: str) -> List[str]:
    """
    Extract and normalize all wiki links from a page

    Args:
        soup: BeautifulSoup object
        base_url: Base URL for resolving relative links

    Returns:
        List of normalized URLs
    """
    links = []

    # Find all links in the content area
    content_div = soup.find('div', {'class': 'mw-parser-output'})

    if not content_div:
        content_div = soup

    for link in content_div.find_all('a', href=True):
        href = link['href']

        # Skip empty hrefs
        if not href:
            continue

        # Convert relative URLs to absolute
        if href.startswith('/'):
            full_url = config.BASE_URL + href
        elif href.startswith('http'):
            full_url = href
        else:
            continue

        # Normalize and check if should include
        normalized = normalize_url(full_url)

        if should_include_url(normalized):
            links.append(normalized)

    return list(set(links))  # Remove duplicates
