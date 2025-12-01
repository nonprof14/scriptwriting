#!/usr/bin/env python3
"""
Data Verification Script
Validates and tests the quality of scraped SpongeBob wiki data
"""

import json
import sys
from collections import Counter, defaultdict
from typing import List, Dict
import config


def load_chunks(filename: str = config.OUTPUT_FILE) -> List[Dict]:
    """
    Load chunks from JSONL file

    Args:
        filename: Path to JSONL file

    Returns:
        List of chunk dictionaries
    """
    chunks = []

    try:
        with open(filename, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                try:
                    chunk = json.loads(line)
                    chunks.append(chunk)
                except json.JSONDecodeError as e:
                    print(f"Error parsing line {line_num}: {e}")

        return chunks

    except FileNotFoundError:
        print(f"Error: File '{filename}' not found")
        print("Run scraper.py first to generate the data")
        sys.exit(1)


def analyze_chunks(chunks: List[Dict]) -> Dict:
    """
    Analyze chunk statistics

    Args:
        chunks: List of chunks

    Returns:
        Statistics dictionary
    """
    stats = {
        'total_chunks': len(chunks),
        'unique_pages': len(set(c['metadata']['source_url'] for c in chunks)),
        'by_type': Counter(c['metadata']['page_type'] for c in chunks),
        'by_character': Counter(),
        'avg_chunk_length': 0,
        'min_chunk_length': float('inf'),
        'max_chunk_length': 0,
        'chunks_per_page': defaultdict(int),
    }

    total_length = 0

    for chunk in chunks:
        metadata = chunk['metadata']

        # Text length stats
        text_len = len(metadata['text'])
        total_length += text_len
        stats['min_chunk_length'] = min(stats['min_chunk_length'], text_len)
        stats['max_chunk_length'] = max(stats['max_chunk_length'], text_len)

        # Character mentions
        for char in metadata.get('characters_mentioned', []):
            stats['by_character'][char] += 1

        # Chunks per page
        stats['chunks_per_page'][metadata['source_url']] += 1

    if chunks:
        stats['avg_chunk_length'] = total_length / len(chunks)
        stats['avg_chunks_per_page'] = sum(stats['chunks_per_page'].values()) / len(stats['chunks_per_page'])

    return stats


def search_chunks(chunks: List[Dict], query: str, limit: int = 5) -> List[Dict]:
    """
    Search for chunks containing a query string

    Args:
        chunks: List of chunks
        query: Search query
        limit: Maximum results

    Returns:
        Matching chunks
    """
    results = []
    query_lower = query.lower()

    for chunk in chunks:
        text = chunk['metadata']['text'].lower()
        if query_lower in text:
            results.append(chunk)
            if len(results) >= limit:
                break

    return results


def print_statistics(stats: Dict):
    """Print statistics in a formatted way"""
    print("=" * 70)
    print("DATA VERIFICATION RESULTS")
    print("=" * 70)
    print()

    print(f"📊 Total chunks: {stats['total_chunks']:,}")
    print(f"📄 Unique pages: {stats['unique_pages']:,}")
    print(f"📏 Average chunk length: {stats['avg_chunk_length']:.0f} characters")
    print(f"📏 Min chunk length: {stats['min_chunk_length']} characters")
    print(f"📏 Max chunk length: {stats['max_chunk_length']} characters")
    print(f"📦 Average chunks per page: {stats.get('avg_chunks_per_page', 0):.1f}")
    print()

    print("By Page Type:")
    print("-" * 70)
    for page_type, count in sorted(stats['by_type'].items(), key=lambda x: -x[1]):
        percentage = (count / stats['total_chunks']) * 100
        print(f"  {page_type:15s}: {count:6,} chunks ({percentage:5.1f}%)")
    print()

    print("Top 15 Most Mentioned Characters:")
    print("-" * 70)
    for char, count in stats['by_character'].most_common(15):
        print(f"  {char:20s}: {count:6,} mentions")
    print()


def print_sample_chunks(chunks: List[Dict], title: str, limit: int = 3):
    """Print sample chunks"""
    print(f"\n{title}")
    print("-" * 70)

    for i, chunk in enumerate(chunks[:limit], 1):
        metadata = chunk['metadata']
        print(f"\n[Sample {i}]")
        print(f"Title: {metadata['page_title']}")
        print(f"Type: {metadata['page_type']}")
        print(f"URL: {metadata['source_url']}")
        print(f"Chunk: {metadata['chunk_index'] + 1}/{metadata['total_chunks']}")
        print(f"Characters: {', '.join(metadata['characters_mentioned']) or 'None detected'}")
        print(f"\nPreview:")
        print(f"{metadata['text_preview']}")

    if not chunks:
        print("No results found")


def verify_specific_queries(chunks: List[Dict]):
    """Run specific verification queries"""
    print("\n" + "=" * 70)
    print("SPECIFIC CONTENT VERIFICATION")
    print("=" * 70)

    # Test queries from the requirements
    queries = [
        ("Patrick's personality", "character"),
        ("Krusty Krab", "location"),
        ("SpongeBob", "character"),
        ("Bikini Bottom", "location"),
    ]

    for query, expected_type in queries:
        results = search_chunks(chunks, query, limit=2)

        print(f"\n🔍 Query: '{query}' (expected type: {expected_type})")

        if results:
            print(f"✅ Found {len(results)} chunks")
            chunk = results[0]['metadata']
            print(f"   Page: {chunk['page_title']}")
            print(f"   Type: {chunk['page_type']}")
            print(f"   Preview: {chunk['text_preview'][:100]}...")

            # Check if type matches
            if chunk['page_type'] == expected_type:
                print(f"   ✅ Type matches expected: {expected_type}")
            else:
                print(f"   ⚠️  Type mismatch: got {chunk['page_type']}, expected {expected_type}")
        else:
            print(f"❌ No results found")


def check_data_quality(chunks: List[Dict]):
    """Check for data quality issues"""
    print("\n" + "=" * 70)
    print("DATA QUALITY CHECKS")
    print("=" * 70)

    issues = []

    # Check for empty texts
    empty_texts = sum(1 for c in chunks if not c['metadata']['text'].strip())
    if empty_texts > 0:
        issues.append(f"⚠️  {empty_texts} chunks have empty text")

    # Check for very short chunks
    short_chunks = sum(1 for c in chunks if len(c['metadata']['text']) < 50)
    if short_chunks > 0:
        issues.append(f"⚠️  {short_chunks} chunks are shorter than 50 characters")

    # Check for duplicate IDs
    ids = [c['id'] for c in chunks]
    duplicate_ids = len(ids) - len(set(ids))
    if duplicate_ids > 0:
        issues.append(f"⚠️  {duplicate_ids} duplicate chunk IDs found")

    # Check for missing metadata fields
    required_fields = ['source_url', 'page_title', 'page_type', 'text', 'chunk_index']
    for i, chunk in enumerate(chunks[:100]):  # Check first 100
        metadata = chunk.get('metadata', {})
        for field in required_fields:
            if field not in metadata:
                issues.append(f"⚠️  Chunk {i} missing field: {field}")
                break

    # Check character detection
    chunks_with_chars = sum(1 for c in chunks if c['metadata'].get('characters_mentioned'))
    char_percentage = (chunks_with_chars / len(chunks)) * 100 if chunks else 0

    print()
    if issues:
        print("Issues found:")
        for issue in issues[:10]:  # Limit to first 10 issues
            print(f"  {issue}")
        if len(issues) > 10:
            print(f"  ... and {len(issues) - 10} more issues")
    else:
        print("✅ No critical data quality issues found")

    print()
    print(f"Character Detection Rate: {char_percentage:.1f}% of chunks have character mentions")

    if char_percentage < 30:
        print("⚠️  Low character detection rate - check character name list")
    else:
        print("✅ Good character detection rate")


def main():
    """Main verification function"""
    print("\nLoading chunks from", config.OUTPUT_FILE, "...")

    chunks = load_chunks()

    if not chunks:
        print("No chunks found in file")
        return

    print(f"✅ Loaded {len(chunks):,} chunks\n")

    # Analyze and print statistics
    stats = analyze_chunks(chunks)
    print_statistics(stats)

    # Data quality checks
    check_data_quality(chunks)

    # Verify specific queries
    verify_specific_queries(chunks)

    # Show sample chunks from different types
    print("\n" + "=" * 70)
    print("SAMPLE CHUNKS BY TYPE")
    print("=" * 70)

    for page_type in ['character', 'episode', 'transcript', 'location']:
        type_chunks = [c for c in chunks if c['metadata']['page_type'] == page_type]
        if type_chunks:
            print_sample_chunks(type_chunks, f"\n{page_type.upper()} Samples:", limit=1)

    print("\n" + "=" * 70)
    print("VERIFICATION COMPLETE")
    print("=" * 70)


if __name__ == '__main__':
    main()
