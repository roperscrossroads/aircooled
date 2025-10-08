#!/usr/bin/env python3
"""
SRT to Clean Text Converter

Converts SRT subtitle files to clean, readable text by:
- Removing timestamps and sequence numbers
- Removing duplicate/overlapping lines
- Cleaning up [Music] and other metadata tags
- Outputting clean paragraphs
"""

import sys
import re
from pathlib import Path


def clean_srt_line(line):
    """
    Clean a single line of SRT text.

    Args:
        line: Raw line from SRT file

    Returns:
        Cleaned line or None if it should be removed
    """
    line = line.strip()

    # Skip empty lines
    if not line:
        return None

    # Skip sequence numbers (just digits)
    if line.isdigit():
        return None

    # Skip timestamp lines
    if '-->' in line:
        return None

    # Skip metadata tags like [Music], [Applause], etc.
    if re.match(r'^\[.*\]$', line):
        return None

    return line


def convert_srt_to_text(srt_path, output_path):
    """
    Convert an SRT file to clean text.

    Args:
        srt_path: Path to input SRT file
        output_path: Path to output text file
    """
    print(f"Converting: {srt_path.name}")

    # Read and clean lines
    lines = []
    seen = set()  # Track seen lines to avoid duplicates

    with open(srt_path, 'r', encoding='utf-8') as f:
        for line in f:
            cleaned = clean_srt_line(line)

            # Only add non-empty, non-duplicate lines
            if cleaned and cleaned not in seen:
                lines.append(cleaned)
                seen.add(cleaned)

    # Join lines with spaces and clean up extra whitespace
    text = ' '.join(lines)

    # Clean up multiple spaces
    text = re.sub(r'\s+', ' ', text)

    # Add paragraph breaks at natural pauses (simple heuristic)
    # Split into sentences and group them
    sentences = re.split(r'([.!?]+\s)', text)

    # Reconstruct with paragraph breaks every few sentences
    paragraphs = []
    current_paragraph = []

    for i in range(0, len(sentences), 2):
        sentence = sentences[i] if i < len(sentences) else ''
        punctuation = sentences[i + 1] if i + 1 < len(sentences) else ''

        if sentence.strip():
            current_paragraph.append(sentence + punctuation)

            # Create paragraph break every 3-5 sentences
            if len(current_paragraph) >= 4:
                paragraphs.append(''.join(current_paragraph).strip())
                current_paragraph = []

    # Add any remaining sentences
    if current_paragraph:
        paragraphs.append(''.join(current_paragraph).strip())

    # Write output
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n\n'.join(paragraphs))

    print(f"  → Saved to: {output_path.name}")
    print(f"  → Original lines: {len(seen)}, Output chars: {len(text)}")


def main():
    """Main function to convert SRT files."""
    if len(sys.argv) < 2:
        print("Usage: python convert_srt_to_text.py <srt_file_or_directory> [output_dir]")
        print("\nExamples:")
        print("  python convert_srt_to_text.py downloads/")
        print("  python convert_srt_to_text.py downloads/ transcripts/")
        print("  python convert_srt_to_text.py downloads/01-video.srt")
        sys.exit(1)

    input_path = Path(sys.argv[1])
    output_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("transcripts")

    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Converting SRT files to clean text")
    print(f"Output directory: {output_dir.absolute()}")
    print("-" * 60)

    # Process files
    if input_path.is_file():
        # Single file
        if input_path.suffix == '.srt':
            output_path = output_dir / (input_path.stem.replace('.en', '') + '.txt')
            convert_srt_to_text(input_path, output_path)
        else:
            print(f"Error: {input_path} is not an SRT file")
            sys.exit(1)

    elif input_path.is_dir():
        # Directory of files
        srt_files = sorted(input_path.glob('*.srt'))

        if not srt_files:
            print(f"No SRT files found in {input_path}")
            sys.exit(1)

        print(f"Found {len(srt_files)} SRT files\n")

        for srt_file in srt_files:
            # Remove .en from filename if present
            output_name = srt_file.stem.replace('.en', '') + '.txt'
            output_path = output_dir / output_name
            convert_srt_to_text(srt_file, output_path)
            print()

    else:
        print(f"Error: {input_path} not found")
        sys.exit(1)

    print("-" * 60)
    print(f"✓ Conversion complete!")
    print(f"Text files saved to: {output_dir.absolute()}")


if __name__ == "__main__":
    main()
