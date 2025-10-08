#!/usr/bin/env python3
"""
AI Transcript Summarizer with Timestamp Extraction

Uses OpenAI API to analyze video transcripts and extract:
- Detailed summary
- Key topics with timestamps
- Important technical steps
- Tools and parts mentioned
"""

import sys
import os
import json
from pathlib import Path
from openai import OpenAI


def parse_srt_with_timestamps(srt_path):
    """
    Parse SRT file and create a mapping of text to timestamps.

    Args:
        srt_path: Path to SRT file

    Returns:
        List of tuples (timestamp, text)
    """
    entries = []
    current_timestamp = None
    current_text = []

    with open(srt_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    i = 0
    while i < len(lines):
        line = lines[i].strip()

        # Look for timestamp line
        if '-->' in line:
            # Extract start timestamp (format: HH:MM:SS,mmm)
            start_time = line.split('-->')[0].strip()
            # Convert to simpler format (HH:MM:SS)
            timestamp = start_time.split(',')[0]

            # Get the text lines that follow
            i += 1
            text_lines = []
            while i < len(lines) and lines[i].strip() and '-->' not in lines[i]:
                text = lines[i].strip()
                # Skip metadata tags like [Music]
                if not (text.startswith('[') and text.endswith(']')):
                    text_lines.append(text)
                i += 1

            if text_lines:
                entries.append((timestamp, ' '.join(text_lines)))

        i += 1

    return entries


def create_transcript_with_timestamps(entries):
    """
    Create a readable transcript with timestamps every ~30 seconds.

    Args:
        entries: List of (timestamp, text) tuples

    Returns:
        Formatted transcript string
    """
    transcript_parts = []
    last_timestamp = None
    current_chunk = []

    for timestamp, text in entries:
        # Add timestamp marker every ~30 seconds or at start
        if last_timestamp is None or should_add_timestamp(last_timestamp, timestamp):
            if current_chunk:
                transcript_parts.append(' '.join(current_chunk))
                current_chunk = []
            transcript_parts.append(f"\n[{timestamp}]")
            last_timestamp = timestamp

        current_chunk.append(text)

    # Add final chunk
    if current_chunk:
        transcript_parts.append(' '.join(current_chunk))

    return '\n'.join(transcript_parts)


def should_add_timestamp(last_time, current_time):
    """Check if we should add a timestamp marker (every ~30 seconds)."""
    try:
        last_seconds = time_to_seconds(last_time)
        current_seconds = time_to_seconds(current_time)
        return (current_seconds - last_seconds) >= 30
    except:
        return False


def time_to_seconds(timestamp):
    """Convert HH:MM:SS to seconds."""
    parts = timestamp.split(':')
    hours = int(parts[0])
    minutes = int(parts[1])
    seconds = int(parts[2])
    return hours * 3600 + minutes * 60 + seconds


def analyze_transcript(client, transcript_with_timestamps, video_title):
    """
    Use OpenAI API to analyze the transcript.

    Args:
        client: OpenAI client
        transcript_with_timestamps: Full transcript with timestamp markers
        video_title: Title of the video

    Returns:
        Analysis results as a dictionary
    """
    prompt = f"""Analyze this VW engine build video transcript from "{video_title}".

The transcript includes timestamp markers in the format [HH:MM:SS] throughout.

Please provide:

1. **SUMMARY** (2-3 paragraphs)
   - What is covered in this video
   - Main objectives and outcomes
   - Key takeaways

2. **KEY TOPICS WITH TIMESTAMPS**
   - List major topics/sections with their timestamps
   - Format: [HH:MM:SS] Topic name - brief description
   - Focus on distinct phases or significant changes in topic

3. **IMPORTANT TECHNICAL STEPS**
   - Critical procedures or techniques demonstrated
   - Common mistakes to avoid mentioned
   - Measurements, torque specs, or settings mentioned

4. **TOOLS & PARTS**
   - Tools used or mentioned
   - Parts installed or discussed
   - Part numbers if mentioned

5. **QUESTIONS OR PROBLEMS ADDRESSED**
   - Any troubleshooting discussed
   - Questions answered
   - Alternative approaches mentioned

Format your response in clear markdown with the sections above as headers.

Transcript:
{transcript_with_timestamps}
"""

    print(f"  Sending to OpenAI API...")

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "user", "content": prompt}
        ],
        max_tokens=4000,
        temperature=0
    )

    analysis = response.choices[0].message.content

    # Calculate token usage
    input_tokens = response.usage.prompt_tokens
    output_tokens = response.usage.completion_tokens

    return {
        "analysis": analysis,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens
    }


def process_video(client, srt_path, output_dir):
    """
    Process a single video transcript.

    Args:
        client: Anthropic client
        srt_path: Path to SRT file
        output_dir: Output directory for summaries
    """
    video_name = srt_path.stem.replace('.en', '')
    print(f"\nProcessing: {video_name}")

    # Parse SRT with timestamps
    print(f"  Parsing SRT file...")
    entries = parse_srt_with_timestamps(srt_path)

    # Create transcript with timestamp markers
    transcript_with_timestamps = create_transcript_with_timestamps(entries)

    print(f"  Transcript: {len(transcript_with_timestamps)} characters")

    # Analyze with Claude
    result = analyze_transcript(client, transcript_with_timestamps, video_name)

    # Save the analysis
    output_path = output_dir / f"{video_name}_SUMMARY.md"
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(f"# {video_name}\n\n")
        f.write(result["analysis"])
        f.write(f"\n\n---\n")
        f.write(f"*Analyzed with OpenAI API - Input tokens: {result['input_tokens']}, Output tokens: {result['output_tokens']}*\n")

    print(f"  ✓ Summary saved to: {output_path.name}")
    print(f"  Tokens used: {result['input_tokens']} input, {result['output_tokens']} output")

    return result


def main():
    """Main function."""
    if len(sys.argv) < 2:
        print("Usage: python summarize_transcripts.py <srt_file_or_directory> [output_dir]")
        print("\nExamples:")
        print("  python summarize_transcripts.py downloads/01-video.srt")
        print("  python summarize_transcripts.py downloads/ summaries/")
        print("\nRequires OPENAI_API_KEY environment variable to be set.")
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

    input_path = Path(sys.argv[1])
    output_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("summaries")

    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"AI Transcript Summarizer")
    print(f"Output directory: {output_dir.absolute()}")
    print("-" * 60)

    # Process files
    total_input_tokens = 0
    total_output_tokens = 0

    if input_path.is_file():
        # Single file
        if input_path.suffix == '.srt':
            result = process_video(client, input_path, output_dir)
            total_input_tokens += result['input_tokens']
            total_output_tokens += result['output_tokens']
        else:
            print(f"Error: {input_path} is not an SRT file")
            sys.exit(1)

    elif input_path.is_dir():
        # Directory of files
        srt_files = sorted(input_path.glob('*.srt'))

        if not srt_files:
            print(f"No SRT files found in {input_path}")
            sys.exit(1)

        print(f"Found {len(srt_files)} SRT files")

        for i, srt_file in enumerate(srt_files, 1):
            print(f"\n[{i}/{len(srt_files)}]")
            result = process_video(client, srt_file, output_dir)
            total_input_tokens += result['input_tokens']
            total_output_tokens += result['output_tokens']

    else:
        print(f"Error: {input_path} not found")
        sys.exit(1)

    # Print summary
    print("\n" + "=" * 60)
    print("✓ All summaries complete!")
    print(f"Summaries saved to: {output_dir.absolute()}")
    print(f"\nTotal tokens used:")
    print(f"  Input:  {total_input_tokens:,}")
    print(f"  Output: {total_output_tokens:,}")

    # Estimate cost (GPT-4o-mini pricing: $0.15/1M input, $0.60/1M output)
    input_cost = (total_input_tokens / 1_000_000) * 0.15
    output_cost = (total_output_tokens / 1_000_000) * 0.60
    total_cost = input_cost + output_cost
    print(f"  Estimated cost: ${total_cost:.4f}")


if __name__ == "__main__":
    main()
