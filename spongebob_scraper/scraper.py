#!/usr/bin/env python3
"""
SpongeBob Wiki Scraper
Scrapes content from spongebob.fandom.com for RAG pipeline
"""

import argparse
import json
import time
import sys
from collections import deque, defaultdict
from typing import Set, Dict, List, Optional
import requests
from bs4 import BeautifulSoup
from tqdm import tqdm

import config
import utils


class SpongeBobScraper:
    """Main scraper class for SpongeBob wiki"""

    def __init__(self, max_pages: int = config.MAX_PAGES,
                 resume: bool = False,
                 category: Optional[str] = None):
        """
        Initialize scraper

        Args:
            max_pages: Maximum pages to scrape
            resume: Resume from checkpoint
            category: Filter by category (characters, locations, episodes)
        """
        self.max_pages = max_pages
        self.category = category

        # URL management
        self.url_queue = deque()
        self.visited_urls: Set[str] = set()
        self.failed_urls: Set[str] = set()

        # Statistics
        self.stats = {
            'total_pages': 0,
            'total_chunks': 0,
            'skipped_pages': 0,
            'failed_pages': 0,
            'by_type': defaultdict(int),
        }

        # Session for requests
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': config.USER_AGENT})

        # Output file handle
        self.output_file = None

        # Initialize or resume
        if resume:
            self.load_checkpoint()
        else:
            self.initialize_queue()

    def initialize_queue(self):
        """Initialize URL queue with seed URLs"""
        seed_urls = config.SEED_URLS

        # Filter by category if specified
        if self.category:
            if self.category == 'characters':
                seed_urls = config.MAIN_CHARACTERS + [config.CATEGORY_PAGES[0]]
            elif self.category == 'locations':
                seed_urls = config.KEY_LOCATIONS
            elif self.category == 'episodes':
                seed_urls = config.EPISODE_LISTS

        for url in seed_urls:
            normalized = utils.normalize_url(url)
            if normalized not in self.visited_urls:
                self.url_queue.append((normalized, 0))  # (url, depth)

    def save_checkpoint(self):
        """Save progress checkpoint"""
        checkpoint = {
            'visited_urls': list(self.visited_urls),
            'failed_urls': list(self.failed_urls),
            'url_queue': list(self.url_queue),
            'stats': dict(self.stats),
        }

        with open(config.CHECKPOINT_FILE, 'w') as f:
            json.dump(checkpoint, f, indent=2)

        print(f"Checkpoint saved to {config.CHECKPOINT_FILE}")

    def load_checkpoint(self):
        """Load progress from checkpoint"""
        try:
            with open(config.CHECKPOINT_FILE, 'r') as f:
                checkpoint = json.load(f)

            self.visited_urls = set(checkpoint.get('visited_urls', []))
            self.failed_urls = set(checkpoint.get('failed_urls', []))
            self.url_queue = deque(checkpoint.get('url_queue', []))
            self.stats = defaultdict(int, checkpoint.get('stats', {}))

            # Convert nested dict
            if 'by_type' in self.stats:
                self.stats['by_type'] = defaultdict(int, self.stats['by_type'])

            print(f"Resumed from checkpoint: {len(self.visited_urls)} pages already scraped")

        except FileNotFoundError:
            print("No checkpoint found, starting fresh")
            self.initialize_queue()
        except Exception as e:
            print(f"Error loading checkpoint: {e}")
            self.initialize_queue()

    def fetch_page(self, url: str) -> Optional[BeautifulSoup]:
        """
        Fetch a page with retries and error handling

        Args:
            url: URL to fetch

        Returns:
            BeautifulSoup object or None if failed
        """
        for attempt in range(config.MAX_RETRIES):
            try:
                response = self.session.get(
                    url,
                    timeout=config.REQUEST_TIMEOUT
                )

                # Check for rate limiting
                if response.status_code == 429:
                    retry_after = int(response.headers.get('Retry-After', 60))
                    print(f"Rate limited. Waiting {retry_after} seconds...")
                    time.sleep(retry_after)
                    continue

                response.raise_for_status()

                # Parse with BeautifulSoup
                soup = BeautifulSoup(response.content, 'lxml')
                return soup

            except requests.exceptions.RequestException as e:
                if attempt < config.MAX_RETRIES - 1:
                    wait_time = config.RETRY_DELAY * (2 ** attempt)
                    print(f"Error fetching {url}: {e}. Retrying in {wait_time}s...")
                    time.sleep(wait_time)
                else:
                    print(f"Failed to fetch {url} after {config.MAX_RETRIES} attempts: {e}")
                    return None

        return None

    def process_page(self, url: str) -> List[Dict]:
        """
        Process a single page

        Args:
            url: URL to process

        Returns:
            List of chunk metadata dictionaries
        """
        # Fetch page
        soup = self.fetch_page(url)
        if not soup:
            self.failed_urls.add(url)
            self.stats['failed_pages'] += 1
            return []

        # Extract title
        title_tag = soup.find('h1', {'class': 'page-header__title'})
        if not title_tag:
            title_tag = soup.find('title')

        if title_tag:
            title = utils.clean_title(title_tag.get_text(strip=True))
        else:
            title = url.split('/')[-1].replace('_', ' ')

        # Classify page type
        page_type = utils.classify_page_type(url, title)

        # Extract main content
        content = utils.extract_main_content(soup)

        if not content or len(content) < config.MIN_CHUNK_SIZE:
            self.stats['skipped_pages'] += 1
            return []

        # Chunk the content
        chunks = utils.chunk_text(content)

        if not chunks:
            self.stats['skipped_pages'] += 1
            return []

        # Create metadata for each chunk
        chunk_metadata_list = []
        total_chunks = len(chunks)

        for i, chunk_text in enumerate(chunks):
            metadata = utils.create_chunk_metadata(
                url=url,
                title=title,
                page_type=page_type,
                chunk_text=chunk_text,
                chunk_index=i,
                total_chunks=total_chunks
            )
            chunk_metadata_list.append(metadata)

        # Update stats
        self.stats['total_pages'] += 1
        self.stats['total_chunks'] += len(chunks)
        self.stats['by_type'][page_type] += len(chunks)

        # Extract new URLs to crawl
        new_links = utils.extract_links(soup, url)

        return chunk_metadata_list, new_links

    def write_chunks(self, chunks: List[Dict]):
        """
        Write chunks to output file

        Args:
            chunks: List of chunk metadata
        """
        if not self.output_file:
            self.output_file = open(config.OUTPUT_FILE, 'a', encoding='utf-8')

        for chunk in chunks:
            json_line = json.dumps(chunk, ensure_ascii=False)
            self.output_file.write(json_line + '\n')

        # Flush to ensure data is written
        self.output_file.flush()

    def crawl(self):
        """Main crawling loop"""
        print("=" * 60)
        print("SpongeBob Wiki Scraper")
        print("=" * 60)
        print(f"Max pages: {self.max_pages}")
        print(f"Output file: {config.OUTPUT_FILE}")
        if self.category:
            print(f"Category filter: {self.category}")
        print("=" * 60)
        print()

        # Progress bar
        pbar = tqdm(total=self.max_pages, desc="Scraping", unit="pages")
        pbar.update(len(self.visited_urls))

        try:
            while self.url_queue and len(self.visited_urls) < self.max_pages:
                # Get next URL
                url, depth = self.url_queue.popleft()

                # Skip if already visited
                if url in self.visited_urls:
                    continue

                # Skip if depth exceeds max
                if depth > config.MAX_DEPTH:
                    continue

                # Mark as visited
                self.visited_urls.add(url)

                # Process page
                result = self.process_page(url)

                if result:
                    chunks, new_links = result

                    # Write chunks
                    if chunks:
                        self.write_chunks(chunks)

                        # Update progress bar
                        pbar.set_postfix({
                            'chunks': self.stats['total_chunks'],
                            'type': list(chunks[0]['metadata']['page_type']) if chunks else 'N/A'
                        })

                    # Add new URLs to queue
                    for link in new_links:
                        if link not in self.visited_urls and link not in [u[0] for u in self.url_queue]:
                            self.url_queue.append((link, depth + 1))

                # Update progress bar
                pbar.update(1)

                # Save checkpoint periodically
                if len(self.visited_urls) % config.CHECKPOINT_INTERVAL == 0:
                    self.save_checkpoint()

                # Print detailed progress periodically
                if len(self.visited_urls) % config.PROGRESS_INTERVAL == 0:
                    self.print_progress()

                # Polite crawling delay
                time.sleep(config.REQUEST_DELAY)

        except KeyboardInterrupt:
            print("\n\nScraping interrupted by user")
            self.save_checkpoint()
        finally:
            pbar.close()
            if self.output_file:
                self.output_file.close()

            # Save final checkpoint
            self.save_checkpoint()

            # Print final statistics
            self.print_final_stats()

    def print_progress(self):
        """Print progress update"""
        total = len(self.visited_urls)
        percent = (total / self.max_pages) * 100 if self.max_pages else 0

        print(f"\n[{total}/{self.max_pages}] Progress: {percent:.1f}% complete, "
              f"{self.stats['total_chunks']} chunks so far")

    def print_final_stats(self):
        """Print final statistics"""
        print("\n")
        print("=" * 60)
        print("SCRAPING COMPLETE")
        print("=" * 60)
        print(f"Total pages scraped: {self.stats['total_pages']}")
        print(f"Total pages skipped: {self.stats['skipped_pages']} (duplicates/errors)")
        print(f"Total pages failed: {self.stats['failed_pages']}")
        print(f"Total chunks created: {self.stats['total_chunks']}")
        print()
        print("By type:")

        for page_type, count in sorted(self.stats['by_type'].items()):
            print(f"  {page_type}: {count} chunks")

        print()
        print(f"Output file: {config.OUTPUT_FILE}")
        print(f"Checkpoint file: {config.CHECKPOINT_FILE}")
        print("=" * 60)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Scrape SpongeBob wiki for RAG pipeline'
    )
    parser.add_argument(
        '--max-pages',
        type=int,
        default=config.MAX_PAGES,
        help=f'Maximum pages to scrape (default: {config.MAX_PAGES})'
    )
    parser.add_argument(
        '--resume',
        action='store_true',
        help='Resume from checkpoint'
    )
    parser.add_argument(
        '--category',
        choices=['characters', 'locations', 'episodes'],
        help='Scrape only specific category'
    )

    args = parser.parse_args()

    # Create scraper
    scraper = SpongeBobScraper(
        max_pages=args.max_pages,
        resume=args.resume,
        category=args.category
    )

    # Start crawling
    scraper.crawl()


if __name__ == '__main__':
    main()
