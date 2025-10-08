# YouTube Playlist Transcription & Summarization Project

## Setup Instructions

### 1. Create Python Virtual Environment

```bash
# Install python3-venv if needed
sudo apt install python3.12-venv -y

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate
```

### 2. Install Dependencies

```bash
# Upgrade pip
pip install --upgrade pip

# Install yt-dlp for YouTube downloads
pip install yt-dlp

# Install Whisper for transcription (choose one):
# Option A: Local Whisper (slower, free)
pip install openai-whisper

# Option B: OpenAI API (faster, requires API key)
pip install openai

# Install AI API for summarization (choose one):
pip install openai      # For OpenAI GPT
pip install anthropic   # For Claude API
```

### 3. Next Steps

1. Download playlist as audio files using yt-dlp
2. Transcribe audio using Whisper
3. Summarize transcripts using AI
4. Organize output (transcripts + summaries)

## Project Structure (Planned)

```
vids/
├── venv/                   # Virtual environment
├── downloads/              # Downloaded audio files
├── transcripts/            # Generated transcripts
├── summaries/              # AI summaries
├── download_playlist.py    # Main script
└── CLAUDE.md              # This file
```

## Commands to Remember

```bash
# Activate venv
source venv/bin/activate

# Deactivate venv
deactivate

# Run script (once created)
python download_playlist.py <playlist_url>
```
