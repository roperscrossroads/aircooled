#!/usr/bin/env python3
"""
YouTube Playlist Subtitle Downloader

Downloads subtitles (auto-generated and manual) from all videos in a YouTube playlist.
Keeps original format and converts to SRT for easy parsing.
"""

import sys
import os
import subprocess
from pathlib import Path


def download_playlist_subtitles(playlist_url, output_dir="downloads"):
    """
    Download subtitles from all videos in a YouTube playlist.

    Args:
        playlist_url: URL of the YouTube playlist
        output_dir: Directory to save subtitles (default: downloads)
    """
    # Create output directory if it doesn't exist
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    print(f"Downloading subtitles from playlist: {playlist_url}")
    print(f"Output directory: {output_path.absolute()}")
    print("-" * 60)

    # yt-dlp command with subtitle options
    cmd = [
        "./venv/bin/yt-dlp",
        "--write-auto-subs",           # Download auto-generated subtitles
        "--write-subs",                 # Also download manual subtitles if available
        "--sub-langs", "en",            # Download English subtitles
        "--convert-subs", "srt",        # Convert to SRT format
        "--skip-download",              # Don't download video/audio
        "--sleep-interval", "10",       # Wait 10 seconds between downloads
        "--max-sleep-interval", "20",   # Randomize up to 20 seconds
        "--sleep-subtitles", "5",       # Wait 5 seconds before subtitle downloads
        "--output", f"{output_dir}/%(playlist_index)s-%(title)s.%(ext)s",  # Naming pattern
        "--restrict-filenames",         # Use only ASCII characters in filenames
        "--no-overwrites",              # Don't overwrite existing files
        "--ignore-errors",              # Continue on download errors
        "--no-warnings",                # Suppress warnings
        playlist_url
    ]

    try:
        # Run yt-dlp
        result = subprocess.run(cmd, check=True, text=True, capture_output=True)
        print(result.stdout)
        print("-" * 60)
        print("✓ Download complete!")
        print(f"Subtitles saved to: {output_path.absolute()}")

    except subprocess.CalledProcessError as e:
        print(f"Error downloading playlist: {e}")
        print(f"Output: {e.stdout}")
        print(f"Error: {e.stderr}")
        sys.exit(1)
    except FileNotFoundError:
        print("Error: yt-dlp not found. Make sure the virtual environment is set up correctly.")
        print("Run: python3 -m venv venv && ./venv/bin/pip install yt-dlp")
        sys.exit(1)


def main():
    if len(sys.argv) < 2:
        print("Usage: python download_playlist.py <playlist_url> [output_dir]")
        print("\nExample:")
        print("  python download_playlist.py 'https://www.youtube.com/playlist?list=...'")
        print("  python download_playlist.py 'https://www.youtube.com/playlist?list=...' transcripts")
        sys.exit(1)

    playlist_url = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "downloads"

    download_playlist_subtitles(playlist_url, output_dir)


if __name__ == "__main__":
    main()
