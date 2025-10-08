# VW Engine Build Series - Searchable Video Summaries

AI-generated summaries of a 24-part VW engine build video series with full-text search and clickable timestamp links.

**[🔍 View the Searchable Index](summaries-withlinks/)** (requires local server or GitHub Pages)

## 🎯 What This Is

This repository contains AI-processed summaries of the complete "How to Build a CB Performance 2017cc Builder's Choice VW Engine" video series from YouTube. Each video has been transcribed and analyzed to extract:

- Detailed summaries and key takeaways
- Timestamped topics that link directly to YouTube
- Technical specifications and measurements
- Tools and parts mentioned
- Common problems and solutions

**Total Processing Cost: $0.06** using OpenAI's gpt-4o-mini model

## 🚀 How to View

### Option 1: View Locally (Recommended)

The searchable interface requires a local web server due to browser security restrictions:

```bash
cd summaries-withlinks
python3 -m http.server 3000
```

Then open in your browser:
- **http://localhost:3000** ✅ (use this)
- **http://127.0.0.1:3000** ✅ (also works)

**Features:**
- 🔍 Full-text search across all 24 videos
- ⏱️ Click any timestamp to jump to that moment on YouTube
- 📱 Works on mobile for quick reference while working

### Option 2: GitHub Pages (Public Access)

To share this publicly:

1. Push this repository to GitHub
2. Go to **Settings → Pages**
3. **Source**: Deploy from branch
4. **Branch**: `main`
5. **Folder**: `/summaries-withlinks`
6. Click **Save**

Your site will be live at: `https://yourusername.github.io/repo-name/`

### Option 3: Browse Markdown Files

You can also view the markdown files directly:
- [Master Index](summaries-withlinks/INDEX.md) - Overview and all video links
- Individual summaries in `summaries-withlinks/part-XX-topic.md`

All timestamp links work in any markdown viewer.

## ✨ Features

- **🔍 Full-Text Search**: Instantly search "torque spec", "oil pump", "compression ratio", etc. across all videos
- **⏱️ Clickable Timestamps**: Every timestamp is a link that jumps directly to that moment on YouTube
- **📱 Mobile Friendly**: Works great on phones for quick reference while working
- **📚 Master Index**: Complete overview of the series with learning outcomes
- **🎥 Direct Video Links**: Each summary links to its full YouTube video
- **⚡ Zero Build Required**: Pure HTML + Markdown, works anywhere
- **🌐 Offline Capable**: Download and use without internet (except YouTube links)

## 📁 Repository Structure

```
aircooled/
├── summaries-withlinks/       # 🌟 Main content directory
│   ├── index.html             # Docsify search interface
│   ├── INDEX.md               # Master overview (START HERE)
│   ├── .nojekyll             # GitHub Pages config
│   └── part-*.md             # Individual video summaries (24 files)
├── downloads/                 # Original subtitle files (.srt)
├── summaries/                 # Raw summaries without links
├── transcripts/               # Plain text transcripts
├── video_ids.csv             # YouTube video ID mapping
├── 01 download_playlist.py   # Script: Download subtitles
├── 02 convert_srt_to_text.py # Script: Convert SRT to text
├── 03 summarize_transcripts.py # Script: Generate AI summaries
├── 04 create_master_index.py # Script: Create master index
├── 05 add_links_to_summaries.py # Script: Add timestamp links
└── README.md                 # This file
```

## 🎬 Video Series Coverage

The series covers building a complete 2017cc VW performance engine in 24 parts:

- **Parts 1-8**: Foundation (unboxing, case inspection, preparation, painting)
- **Parts 9-15**: Assembly (short block, long block, compression ratio, flywheel)
- **Parts 16-24**: Finishing (tins, linkage, alternator, exhaust, oil lines)

Each summary includes:
- What's covered and key takeaways
- Key topics with clickable timestamps
- Technical specifications and measurements
- Tools and parts used
- Problems addressed and solutions

## 💡 Usage Tips

### Searching
- Try: "torque", "oil pump", "clearance", "gasket", "compression ratio"
- Search finds content across all 24 videos instantly
- Results show which part/video and the relevant section

### Navigation
- Use browser back/forward buttons between summaries
- Bookmark specific summaries - each has its own URL
- Click timestamps to jump to exact moments in videos

### Best Practices
- **While working**: Open on mobile for quick reference
- **Planning builds**: Read master index for overview
- **Troubleshooting**: Search for specific issues
- **Learning**: Watch video + read summary for best retention

## 🛠️ Technical Details

### Processing Pipeline
1. Downloaded YouTube auto-generated subtitles (.srt files)
2. Extracted timestamps and text
3. Analyzed with OpenAI gpt-4o-mini to extract:
   - Structured summaries
   - Key topics with timestamps
   - Technical steps and specifications
4. Added clickable YouTube timestamp links
5. Created searchable web interface with Docsify

### AI Model
- **Model**: OpenAI gpt-4o-mini
- **Cost**: $0.15/1M input tokens, $0.60/1M output tokens
- **Actual cost**: $0.06 for all 24 videos
- **Time**: ~10 minutes total processing

### Search Technology
- **Docsify**: Zero-config documentation site generator
- **Search**: Client-side full-text search plugin
- **No backend**: Everything runs in the browser

## 📊 Cost Breakdown

- 24 videos processed
- ~50,000 tokens total
- **Total cost: $0.06**

This is approximately **20x cheaper** than using Claude Sonnet or GPT-4, making it ideal for processing entire video series.

## 🎓 Learning Outcomes

After reviewing these summaries, you'll understand:
- Complete VW air-cooled engine assembly process from start to finish
- Critical measurements, torque specs, and tolerances
- Common mistakes to avoid and how to fix them
- Professional tips and techniques from experienced builders
- Tool requirements for each phase of the build
- Troubleshooting approaches for common issues

Perfect for:
- VW enthusiasts learning engine building
- Builders looking for quick reference during projects
- Students studying air-cooled engine design
- Anyone who wants to learn without watching 10+ hours of video

## 🔧 Troubleshooting

**Page shows "Loading..." forever:**
- Make sure you're using `http://localhost:3000` not `file://` or `http://0.0.0.0:3000`
- Check that the Python server is running
- Try a hard refresh: Ctrl+Shift+R (or Cmd+Shift+R on Mac)

**Links don't work:**
- Hard refresh the page to clear cache
- Make sure you're in the `summaries-withlinks/` directory when starting the server
- Check browser console (F12) for errors

**Search not working:**
- Wait a few seconds after page loads for search index to build
- Try refreshing the page
- Make sure JavaScript is enabled

## 📝 License

Educational content for learning purposes. Original videos by CB Performance.

---

*Generated to help VW enthusiasts learn engine building without watching 10+ hours of video. Perfect for quick reference while working on your own project.*

**Questions or issues?** Check the [Issues](../../issues) page or browse the summaries directly in the `summaries-withlinks/` folder.
