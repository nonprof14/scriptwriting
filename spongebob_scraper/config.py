"""
Configuration file for SpongeBob Wiki Scraper
Contains URLs, settings, and constants for the scraping pipeline
"""

# Base URL
BASE_URL = "https://spongebob.fandom.com"

# Priority URLs to scrape (seed URLs)
MAIN_CHARACTERS = [
    "https://spongebob.fandom.com/wiki/SpongeBob_SquarePants_(character)",
    "https://spongebob.fandom.com/wiki/Patrick_Star",
    "https://spongebob.fandom.com/wiki/Squidward_Tentacles",
    "https://spongebob.fandom.com/wiki/Eugene_H._Krabs",
    "https://spongebob.fandom.com/wiki/Sheldon_J._Plankton",
    "https://spongebob.fandom.com/wiki/Sandy_Cheeks",
    "https://spongebob.fandom.com/wiki/Gary_the_Snail",
    "https://spongebob.fandom.com/wiki/Mrs._Puff",
    "https://spongebob.fandom.com/wiki/Pearl_Krabs",
    "https://spongebob.fandom.com/wiki/Karen_Plankton",
]

KEY_LOCATIONS = [
    "https://spongebob.fandom.com/wiki/Bikini_Bottom",
    "https://spongebob.fandom.com/wiki/Krusty_Krab",
    "https://spongebob.fandom.com/wiki/Chum_Bucket",
    "https://spongebob.fandom.com/wiki/SpongeBob's_house",
    "https://spongebob.fandom.com/wiki/Squidward's_house",
    "https://spongebob.fandom.com/wiki/Patrick's_house",
    "https://spongebob.fandom.com/wiki/Mrs._Puff's_Boating_School",
    "https://spongebob.fandom.com/wiki/Jellyfish_Fields",
    "https://spongebob.fandom.com/wiki/Goo_Lagoon",
    "https://spongebob.fandom.com/wiki/Rock_Bottom",
]

EPISODE_LISTS = [
    "https://spongebob.fandom.com/wiki/List_of_episodes",
    "https://spongebob.fandom.com/wiki/List_of_transcripts",
]

CATEGORY_PAGES = [
    "https://spongebob.fandom.com/wiki/Category:Characters",
]

# All seed URLs
SEED_URLS = MAIN_CHARACTERS + KEY_LOCATIONS + EPISODE_LISTS + CATEGORY_PAGES

# URL patterns to include
INCLUDE_PATTERNS = [
    r'/wiki/[^/]+$',  # Main wiki pages
    r'/wiki/.+/Transcript$',  # Transcript pages
    r'/wiki/List_of_.+',  # List pages
]

# URL patterns to exclude
EXCLUDE_PATTERNS = [
    r'\?action=',
    r'\?from=',
    r'\?offset=',
    r'/wiki/Category:',
    r'/wiki/Special:',
    r'/wiki/User:',
    r'/wiki/User_talk:',
    r'/wiki/Talk:',
    r'/wiki/File:',
    r'/wiki/Template:',
    r'/wiki/Thread:',
    r'/wiki/Message_Wall:',
    r'/wiki/Blog:',
    r'/wiki/Help:',
    r'/wiki/MediaWiki:',
    r'/wiki/Forum:',
    r'#',  # Anchor links
]

# Character names for detection
CHARACTER_NAMES = [
    'SpongeBob', 'Patrick', 'Squidward', 'Mr. Krabs', 'Plankton',
    'Sandy', 'Gary', 'Mrs. Puff', 'Pearl', 'Karen',
    'Mermaid Man', 'Barnacle Boy', 'Larry', 'Flying Dutchman',
    'Squilliam', 'Patchy', 'King Neptune', 'Man Ray',
    'Dirty Bubble', 'Old Man Jenkins', 'Bubble Bass',
]

# Scraping settings
REQUEST_DELAY = 1.5  # Seconds between requests
REQUEST_TIMEOUT = 30  # Seconds
MAX_RETRIES = 3
RETRY_DELAY = 5  # Initial retry delay (exponential backoff)
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'

# Chunking settings
CHUNK_SIZE_CHARS = 1600  # ~400 tokens
OVERLAP_CHARS = 200  # ~50 tokens
MIN_CHUNK_SIZE = 50  # Minimum characters for a chunk

# Progress tracking
CHECKPOINT_INTERVAL = 100  # Save checkpoint every N pages
PROGRESS_INTERVAL = 50  # Print progress every N pages

# Output files
OUTPUT_FILE = 'spongebob_wiki_chunks.jsonl'
CHECKPOINT_FILE = 'scrape_checkpoint.json'
STATS_FILE = 'scrape_stats.json'

# Crawl limits
MAX_PAGES = 2000  # Maximum pages to crawl
MAX_DEPTH = 3  # Maximum link depth from seed URLs
