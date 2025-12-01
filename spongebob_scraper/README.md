# SpongeBob Wiki Scraper

A Python web scraper for extracting content from the SpongeBob Fandom wiki (https://spongebob.fandom.com) for use in RAG (Retrieval Augmented Generation) pipelines.

## Overview

This scraper crawls the SpongeBob wiki and extracts clean, chunked content that can be embedded and stored in a vector database like Pinecone. It's designed to provide high-quality lore data for AI-powered scriptwriting systems.

### Features

- **Intelligent Crawling**: Starts from seed URLs and discovers related pages
- **Content Cleaning**: Removes navigation, ads, and UI elements
- **Smart Chunking**: Splits content into ~400 token chunks with overlap
- **Character Detection**: Identifies character mentions in each chunk
- **Resume Capability**: Can resume interrupted scrapes from checkpoints
- **Polite Scraping**: Respects rate limits with configurable delays
- **Progress Tracking**: Real-time progress bars and statistics

## Installation

```bash
# Clone or navigate to the directory
cd spongebob_scraper

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Basic Usage

Scrape the full wiki (up to 2000 pages):

```bash
python scraper.py
```

### Resume Interrupted Scrape

If the scraper is interrupted, resume from the last checkpoint:

```bash
python scraper.py --resume
```

### Scrape Specific Category

Scrape only characters:

```bash
python scraper.py --category characters
```

Scrape only locations:

```bash
python scraper.py --category locations
```

Scrape only episodes:

```bash
python scraper.py --category episodes
```

### Limit Pages (Testing)

For testing or limited scrapes:

```bash
python scraper.py --max-pages 50
```

### Combined Options

```bash
python scraper.py --category characters --max-pages 100 --resume
```

## Output Format

The scraper outputs a JSONL file (`spongebob_wiki_chunks.jsonl`) where each line is a JSON object:

```json
{
  "id": "a1b2c3d4e5f6...",
  "metadata": {
    "source_url": "https://spongebob.fandom.com/wiki/Patrick_Star",
    "page_title": "Patrick Star",
    "page_type": "character",
    "chunk_index": 0,
    "total_chunks": 15,
    "characters_mentioned": ["Patrick", "SpongeBob", "Squidward"],
    "text": "Patrick Star is a fictional character...",
    "text_preview": "Patrick Star is a fictional character in the American animated television series SpongeBob SquarePants. He is voiced by actor Bill Fagerbakke..."
  }
}
```

### Page Types

- `character`: Character pages
- `episode`: Episode description pages
- `transcript`: Episode transcript pages (dialogue)
- `location`: Location/place pages
- `other`: Other wiki pages

## Configuration

Edit `config.py` to customize:

- **Seed URLs**: Starting points for crawling
- **Request Delays**: Time between requests (default: 1.5s)
- **Chunk Settings**: Size and overlap (default: 1600 chars, 200 overlap)
- **Max Pages**: Maximum pages to crawl (default: 2000)
- **Character List**: Characters to detect in text

## File Structure

```
spongebob_scraper/
├── scraper.py              # Main scraper script
├── config.py               # Configuration and settings
├── utils.py                # Helper functions
├── requirements.txt        # Python dependencies
├── README.md               # This file
├── verify_data.py          # Data verification script
├── spongebob_wiki_chunks.jsonl  # Output file (created after scraping)
└── scrape_checkpoint.json       # Progress checkpoint (created during scraping)
```

## How It Works

1. **Initialization**: Loads seed URLs (main characters, locations, episode lists)
2. **Crawling**: Fetches pages using BeautifulSoup, extracts links
3. **Content Extraction**: Removes UI elements, keeps main article content
4. **Chunking**: Splits text into ~400 token segments with 50 token overlap
5. **Character Detection**: Identifies character mentions using regex
6. **Output**: Writes JSONL with metadata for each chunk
7. **Checkpointing**: Saves progress every 100 pages

## URL Filtering

### Included Pages

- Character pages: `/wiki/[CharacterName]`
- Location pages: `/wiki/[LocationName]`
- Episode pages: `/wiki/[EpisodeName]_(Episode)`
- Transcript pages: `/wiki/[EpisodeName]/Transcript`
- List pages: `/wiki/List_of_*`

### Excluded Pages

- Edit/history pages: `?action=`
- Pagination: `?from=`, `?offset=`
- Category indexes: `/wiki/Category:`
- Special pages: `/wiki/Special:`
- User pages: `/wiki/User:`
- Discussion: `/wiki/Talk:`
- Files: `/wiki/File:`
- Templates: `/wiki/Template:`

## Progress Tracking

During scraping, you'll see:

```
Scraping: 25%|████▌             | 500/2000 [10:23<31:11, 1.25s/pages]

[500/2000] Progress: 25.0% complete, 4523 chunks so far
```

## Final Statistics

After completion:

```
========================================
SCRAPING COMPLETE
========================================
Total pages scraped: 1,847
Total pages skipped: 153 (duplicates/errors)
Total chunks created: 18,432

By type:
  character: 3,241 chunks
  episode: 7,823 chunks
  transcript: 4,123 chunks
  location: 1,892 chunks
  other: 1,353 chunks

Output file: spongebob_wiki_chunks.jsonl
Checkpoint file: scrape_checkpoint.json
========================================
```

## Verification

Use the verification script to test data quality:

```bash
python verify_data.py
```

This will:
- Load and validate the JSONL file
- Search for specific content (e.g., "Patrick's personality")
- Display character detection accuracy
- Show sample chunks

## Next Steps (RAG Pipeline)

After scraping:

1. **Embed**: Use OpenAI's `text-embedding-3-small` to create embeddings
2. **Store**: Upload to Pinecone with namespaces (wiki-characters, wiki-episodes, etc.)
3. **Query**: Use semantic search during script generation

Example embedding code:

```python
import openai
import json

# Load chunks
chunks = []
with open('spongebob_wiki_chunks.jsonl', 'r') as f:
    for line in f:
        chunks.append(json.loads(line))

# Embed each chunk
for chunk in chunks:
    text = chunk['metadata']['text']
    embedding = openai.Embedding.create(
        input=text,
        model="text-embedding-3-small"
    )
    chunk['embedding'] = embedding['data'][0]['embedding']
```

## Troubleshooting

### Rate Limiting (429 Errors)

If you get rate limited:
- The scraper automatically handles this with exponential backoff
- Increase `REQUEST_DELAY` in `config.py` (try 2-3 seconds)

### Connection Errors

- Check your internet connection
- The scraper retries failed requests 3 times
- Failed URLs are saved in the checkpoint

### Empty Content

Some pages may have empty content after cleaning. These are automatically skipped and counted in "skipped_pages".

### Memory Issues

If scraping thousands of pages:
- The scraper writes chunks incrementally (doesn't store in memory)
- Checkpoints are lightweight (just URLs and stats)

## Cost Comparison

- **Apify Website Crawler**: ~$0.02/page → $40 for 2000 pages
- **This Scraper**: Free (just your compute time)
- **Expected Runtime**: 30-60 minutes for 2000 pages

## License

This scraper is for educational and research purposes. Always respect the SpongeBob Fandom wiki's terms of service and robots.txt.

## Contributing

To add features:
1. Update `config.py` for new settings
2. Add utility functions to `utils.py`
3. Modify scraping logic in `scraper.py`

## Support

For issues or questions:
- Check the troubleshooting section
- Review `config.py` settings
- Examine checkpoint file for debugging
