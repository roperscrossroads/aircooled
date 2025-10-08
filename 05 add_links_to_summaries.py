#!/usr/bin/env python3
"""
Add YouTube Links to Summaries

Reads summary files and adds clickable YouTube timestamp links
to all timestamps found in the summaries.
"""

import sys
import re
from pathlib import Path


def load_video_ids(csv_path):
    """
    Load video IDs from CSV file.

    Args:
        csv_path: Path to video_ids.csv

    Returns:
        Dict mapping part number to video_id
    """
    video_map = {}

    with open(csv_path, 'r', encoding='utf-8') as f:
        for line in f:
            parts = line.strip().split(',', 2)
            if len(parts) == 3:
                playlist_idx, video_id, title = parts
                # Extract part number from title (e.g., "PART 24" -> 24)
                match = re.search(r'PART\s+(\d+)', title)
                if match:
                    part_num = int(match.group(1))
                    video_map[part_num] = video_id

    return video_map


def timestamp_to_seconds(timestamp):
    """Convert HH:MM:SS or MM:SS to seconds."""
    parts = timestamp.split(':')
    if len(parts) == 3:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
    elif len(parts) == 2:
        return int(parts[0]) * 60 + int(parts[1])
    return 0


def add_links_to_summary(content, video_id):
    """
    Add YouTube links to all timestamps in the summary.

    Args:
        content: Summary markdown content
        video_id: YouTube video ID

    Returns:
        Updated content with clickable timestamp links
    """
    def replace_timestamp(match):
        timestamp = match.group(1)
        seconds = timestamp_to_seconds(timestamp)
        yt_link = f"https://www.youtube.com/watch?v={video_id}&t={seconds}s"
        return f"[{timestamp}]({yt_link})"

    # Replace all [HH:MM:SS] or [MM:SS] timestamps with clickable links
    # Match timestamps that aren't already links
    pattern = r'\[(\d{1,2}:\d{2}(?::\d{2})?)\](?!\()'
    updated_content = re.sub(pattern, replace_timestamp, content)

    return updated_content


def process_summary(summary_path, video_map, output_dir):
    """
    Process a single summary file and add YouTube links.

    Args:
        summary_path: Path to summary file
        video_map: Dict mapping part number to video_id
        output_dir: Output directory
    """
    # Read the summary
    with open(summary_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Extract part number from filename
    match = re.search(r'PART[_\s](\d+)', summary_path.name)
    if not match:
        print(f"  ⚠ Skipping {summary_path.name} - couldn't find PART number")
        return

    part_num = int(match.group(1))

    if part_num not in video_map:
        print(f"  ⚠ Skipping {summary_path.name} - no video ID for PART {part_num}")
        return

    video_id = video_map[part_num]

    # Add YouTube links to timestamps
    updated_content = add_links_to_summary(content, video_id)

    # Add header note about links
    header_note = f"> 🎥 [Watch this video on YouTube](https://www.youtube.com/watch?v={video_id})\n\n"

    # Insert after the first line (title)
    lines = updated_content.split('\n', 1)
    if len(lines) == 2:
        updated_content = lines[0] + '\n\n' + header_note + lines[1]
    else:
        updated_content = header_note + updated_content

    # Save to output directory
    output_path = output_dir / summary_path.name
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(updated_content)

    print(f"  ✓ {summary_path.name}")


def main():
    """Main function."""
    if len(sys.argv) < 2:
        print("Usage: python add_links_to_summaries.py <summaries_dir> [output_dir]")
        print("\nExample:")
        print("  python add_links_to_summaries.py summaries/ summaries-withlinks/")
        sys.exit(1)

    summaries_dir = Path(sys.argv[1])
    output_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("summaries-withlinks")

    if not summaries_dir.exists():
        print(f"Error: {summaries_dir} not found")
        sys.exit(1)

    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)

    # Load video IDs
    video_ids_path = Path("video_ids.csv")
    if not video_ids_path.exists():
        print(f"Error: {video_ids_path} not found")
        print("Run this first to generate video IDs:")
        print('  yt-dlp --flat-playlist --print "%(playlist_index)s,%(id)s,%(title)s" PLAYLIST_URL > video_ids.csv')
        sys.exit(1)

    video_map = load_video_ids(video_ids_path)
    print(f"Loaded {len(video_map)} video IDs")

    # Process all summary files
    summary_files = sorted(summaries_dir.glob('*_SUMMARY.md'))

    if not summary_files:
        print(f"No summary files found in {summaries_dir}")
        sys.exit(1)

    print(f"Found {len(summary_files)} summary files")
    print(f"Output directory: {output_dir.absolute()}")
    print("-" * 60)

    for summary_file in summary_files:
        process_summary(summary_file, video_map, output_dir)

    print("-" * 60)
    print(f"✓ All summaries processed!")
    print(f"Enhanced summaries saved to: {output_dir.absolute()}")


if __name__ == "__main__":
    main()
