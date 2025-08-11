# 🎬 Video Scraper

Simple Python tool to scrape videos from websites and download from YouTube with automatic thumbnails and metadata extraction.

## ✨ Features

- Extract videos from HTML5 `<video>` tags
- Download YouTube videos/playlists with audio
- Auto-generate thumbnails at 2s mark
- Extract metadata (duration, resolution, size)
- Clean terminal interface with progress tracking

## 🚀 Installation

```bash
pip install requests beautifulsoup4 opencv-python yt-dlp
python video_scraper.py
```

## 📁 Output

```
scraped_videos/
├── thumbnails/           # Auto-generated JPG thumbnails
├── *.mp4                # Downloaded videos with audio
└── metadata_*.json      # Video information
```

## 🧪 Test URLs

**Website Scraping:**
```
https://www.w3schools.com/html/html5_video.asp
https://www.tekeye.uk/html/html5-video-test-page
https://www.w3.org/2010/05/video/mediaevents.html
```

**YouTube Examples:**
```
https://www.youtube.com/watch?v=kJQP7kiw5Fk  # Learn Python - 5 min
https://www.youtube.com/watch?v=rfscVS0vtbw  # Python Tutorial
https://www.youtube.com/watch?v=8ext9G7xspg  # Python for Beginners
```

## 🎯 Usage

1. Run `python video_scraper.py`
2. Choose: `1` (Website) or `2` (YouTube) 
3. Enter URL and wait for download
4. Videos saved with thumbnails + metadata

Perfect for educational content archiving and video research! 📚