#!/usr/bin/env python3
"""
Master Index Creator

Reads all video summaries and creates:
1. A master summary of the entire series
2. An organized index with timestamped YouTube links
"""

import sys
import os
import re
from pathlib import Path
from openai import OpenAI


def load_video_ids(csv_path):
    """
    Load video IDs from CSV file.

    Args:
        csv_path: Path to video_ids.csv

    Returns:
        Dict mapping part number to (video_id, title)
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
                    video_map[part_num] = (video_id, title)

    return video_map


def extract_timestamps_from_summary(content):
    """
    Extract timestamps from the KEY TOPICS section.

    Args:
        content: Summary markdown content

    Returns:
        List of (timestamp, topic) tuples
    """
    timestamps = []
    lines = content.split('\n')
    in_topics = False

    for line in lines:
        if 'KEY TOPICS' in line.upper() or 'TOPICS WITH TIMESTAMPS' in line.upper():
            in_topics = True
            continue
        elif line.startswith('##') or line.startswith('**') and in_topics:
            break
        elif in_topics:
            # Match [HH:MM:SS] or [MM:SS] format
            match = re.search(r'\[(\d{1,2}:\d{2}:\d{2}|\d{1,2}:\d{2})\]\s*(.+)', line)
            if match:
                timestamp = match.group(1)
                topic = match.group(2).strip()
                # Clean up topic (remove markdown formatting)
                topic = re.sub(r'\*\*(.+?)\*\*', r'\1', topic)
                topic = topic.split('-')[0].strip() if '-' in topic else topic
                timestamps.append((timestamp, topic))

    return timestamps[:5]  # Return top 5 timestamps


def timestamp_to_seconds(timestamp):
    """Convert HH:MM:SS or MM:SS to seconds."""
    parts = timestamp.split(':')
    if len(parts) == 3:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
    elif len(parts) == 2:
        return int(parts[0]) * 60 + int(parts[1])
    return 0


def read_summaries(summaries_dir):
    """
    Read all summary files.

    Args:
        summaries_dir: Path to summaries directory

    Returns:
        List of tuples (filename, title, content)
    """
    summaries = []
    summary_files = sorted(summaries_dir.glob('*_SUMMARY.md'))

    for summary_file in summary_files:
        with open(summary_file, 'r', encoding='utf-8') as f:
            content = f.read()
            # Extract title (first line after # header)
            lines = content.split('\n')
            title = lines[0].replace('#', '').strip() if lines else summary_file.stem
            summaries.append((summary_file.name, title, content))

    return summaries


def create_master_summary(client, summaries):
    """
    Use OpenAI to create a master summary of all videos.

    Args:
        client: OpenAI client
        summaries: List of (filename, title, content) tuples

    Returns:
        Master summary text and token usage
    """
    # Create a condensed version for the AI to analyze
    condensed = []
    for filename, title, content in summaries:
        # Extract just the SUMMARY section from each
        lines = content.split('\n')
        in_summary = False
        summary_lines = []

        for line in lines:
            if line.startswith('## SUMMARY') or line.startswith('**SUMMARY**'):
                in_summary = True
                continue
            elif line.startswith('##') or line.startswith('**') and in_summary:
                break
            elif in_summary:
                summary_lines.append(line)

        summary_text = '\n'.join(summary_lines).strip()
        condensed.append(f"### {title}\n{summary_text}\n")

    condensed_text = '\n'.join(condensed)

    prompt = f"""You are analyzing a series of VW engine build videos. Below are summaries of each individual video in the series.

Please provide:

1. **SERIES OVERVIEW** (3-4 paragraphs)
   - What this video series covers overall
   - The engine being built and its key specifications
   - The progression/structure of the build
   - Who this series would be valuable for

2. **MAIN THEMES & TOPICS**
   - Major phases of the build (e.g., bottom end, top end, accessories)
   - Key technical concepts covered
   - Special techniques or approaches highlighted

3. **LEARNING OUTCOMES**
   - What viewers will learn from this series
   - Skill level required
   - Tools and knowledge needed

Individual Video Summaries:
{condensed_text}
"""

    print("Creating master summary with OpenAI...")

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "user", "content": prompt}
        ],
        max_tokens=2000,
        temperature=0
    )

    master_summary = response.choices[0].message.content
    input_tokens = response.usage.prompt_tokens
    output_tokens = response.usage.completion_tokens

    return master_summary, input_tokens, output_tokens


def create_index_page(summaries, master_summary, output_path, video_map, input_tokens, output_tokens):
    """
    Create the master index markdown file.

    Args:
        summaries: List of (filename, title, content) tuples
        master_summary: The master summary text
        output_path: Where to save the index
        video_map: Dict mapping part number to (video_id, title)
        input_tokens: Token usage for master summary
        output_tokens: Token usage for master summary
    """
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# VW Engine Build Series - Master Index\n\n")

        # Master summary
        f.write(master_summary)
        f.write("\n\n---\n\n")

        # Index of all videos
        f.write("## Complete Video Index\n\n")
        f.write(f"Total videos: {len(summaries)}\n\n")

        for filename, title, content in summaries:
            # Extract part number from filename
            match = re.search(r'PART[_\s](\d+)', title)
            if not match:
                continue

            part_num = int(match.group(1))

            if part_num not in video_map:
                continue

            video_id, yt_title = video_map[part_num]

            # Clean up the title for display
            display_title = title.replace('_', ' ')

            # Get timestamps from summary
            timestamps = extract_timestamps_from_summary(content)

            # Write part header with full video link
            f.write(f"### Part {part_num}: {yt_title.replace('PART ' + str(part_num) + ' - ', '')}\n\n")
            f.write(f"🎥 [Watch full video](https://www.youtube.com/watch?v={video_id})")
            f.write(f" | 📄 [Read summary](summaries-withlinks/{filename})\n\n")

            # Write timestamped topics
            if timestamps:
                f.write("**Key Topics:**\n")
                for timestamp, topic in timestamps:
                    seconds = timestamp_to_seconds(timestamp)
                    yt_link = f"https://www.youtube.com/watch?v={video_id}&t={seconds}s"
                    f.write(f"- [{timestamp}]({yt_link}) {topic}\n")
                f.write("\n")

        f.write(f"\n---\n")
        f.write(f"*Master summary generated with OpenAI API - Input tokens: {input_tokens}, Output tokens: {output_tokens}*\n")

    print(f"✓ Master index saved to: {output_path}")


def main():
    """Main function."""
    if len(sys.argv) > 1:
        summaries_dir = Path(sys.argv[1])
    else:
        summaries_dir = Path("summaries")

    if not summaries_dir.exists():
        print(f"Error: Directory {summaries_dir} not found")
        sys.exit(1)

    # Check for API key
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("Error: OPENAI_API_KEY environment variable not set")
        print("\nSet it with:")
        print("  export OPENAI_API_KEY='your-api-key-here'")
        sys.exit(1)

    # Initialize OpenAI client
    client = OpenAI(api_key=api_key)

    print(f"Master Index Creator")
    print(f"Reading summaries from: {summaries_dir.absolute()}")
    print("-" * 60)

    # Load video IDs
    video_ids_path = Path("video_ids.csv")
    if not video_ids_path.exists():
        print(f"Error: {video_ids_path} not found")
        print("Run this first to generate video IDs:")
        print('  yt-dlp --flat-playlist --print "%(playlist_index)s,%(id)s,%(title)s" PLAYLIST_URL > video_ids.csv')
        sys.exit(1)

    video_map = load_video_ids(video_ids_path)
    print(f"Loaded {len(video_map)} video IDs")

    # Read all summaries
    summaries = read_summaries(summaries_dir)

    if not summaries:
        print(f"No summary files found in {summaries_dir}")
        sys.exit(1)

    print(f"Found {len(summaries)} summary files")

    # Create master summary
    master_summary, input_tokens, output_tokens = create_master_summary(client, summaries)

    # Create index page
    output_path = summaries_dir / "INDEX.md"
    create_index_page(summaries, master_summary, output_path, video_map, input_tokens, output_tokens)

    print(f"\nTokens used: {input_tokens} input, {output_tokens} output")

    # Estimate cost
    input_cost = (input_tokens / 1_000_000) * 0.15
    output_cost = (output_tokens / 1_000_000) * 0.60
    total_cost = input_cost + output_cost
    print(f"Estimated cost: ${total_cost:.4f}")


if __name__ == "__main__":
    main()
