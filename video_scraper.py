import os
import requests
from bs4 import BeautifulSoup
import cv2
import yt_dlp
import json
from datetime import datetime
from urllib.parse import urljoin

# Setup
OUTPUT_DIR = "scraped_videos"
THUMBNAIL_DIR = f"{OUTPUT_DIR}/thumbnails"
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(THUMBNAIL_DIR, exist_ok=True)



def create_thumbnail(video_path, thumbnail_path):
    """Generate thumbnail at 2 second mark"""
    cap = cv2.VideoCapture(video_path)
    cap.set(cv2.CAP_PROP_POS_MSEC, 2000)
    ret, frame = cap.read()
    if ret:
        cv2.imwrite(thumbnail_path, frame)
    cap.release()

def get_video_info(video_path):
    """Get basic video metadata"""
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    frames = cap.get(cv2.CAP_PROP_FRAME_COUNT)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    duration = frames / fps
    size_mb = round(os.path.getsize(video_path) / (1024 * 1024), 2)
    cap.release()
    
    return {
        "filename": os.path.basename(video_path),
        "duration": f"{int(duration//60):02d}:{int(duration%60):02d}",
        "resolution": f"{width}x{height}",
        "size_mb": size_mb
    }

def save_metadata(videos_data, source_type):
    """Save metadata to JSON"""
    metadata = {
        'scraped_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'source_type': source_type,
        'total_videos': len(videos_data),
        'videos': videos_data
    }
    
    filename = f"{OUTPUT_DIR}/metadata_{source_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    print(f"✓ Metadata saved: {filename}")

def download_video(url, filename):
    """Download video"""
    print(f"📥 Downloading: {os.path.basename(filename)}")
    response = requests.get(url, stream=True)
    with open(filename, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)
    print(f"✓ Downloaded: {os.path.basename(filename)}")

def scrape_website():
    """Scrape videos from website"""
    url = input("Enter webpage URL: ").strip()
    print("🔍 Fetching webpage...")
    
    response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # Find video URLs - use set to remove duplicates
    video_urls = set()
    for video in soup.find_all('video'):
        src = video.get('src') or (video.find('source') and video.find('source').get('src'))
        if src:
            src = urljoin(url, src) if not src.startswith('http') else src
            video_urls.add(src)
    
    video_urls = list(video_urls)
    print(f"✓ Found {len(video_urls)} video(s)")
    
    # Get starting number to avoid overwriting
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # Download and process
    videos_data = []
    for i, video_url in enumerate(video_urls, 1):
        filename = f"{OUTPUT_DIR}/website_video_{timestamp}_{i}.mp4"
        thumbnail_path = f"{THUMBNAIL_DIR}/website_video_{timestamp}_{i}.jpg"
        
        download_video(video_url, filename)
        create_thumbnail(filename, thumbnail_path)
        metadata = get_video_info(filename)
        
        videos_data.append({
            'title': f"Website Video {timestamp}_{i}",
            'source_url': video_url,
            'local_path': filename,
            'thumbnail_path': thumbnail_path,
            'metadata': metadata
        })
        
        print(f"  📊 {metadata['duration']} | {metadata['resolution']} | {metadata['size_mb']} MB")
    
    save_metadata(videos_data, 'website')
    print(f"\n🎉 Downloaded {len(videos_data)} videos!")

def scrape_youtube():
    """Download from YouTube"""
    url = input("Enter YouTube URL: ").strip()
    
    ydl_opts = {
        'outtmpl': f'{OUTPUT_DIR}/%(title)s.%(ext)s',
        'format': 'best[height<=720]+bestaudio/best[height<=720]',
        'merge_output_format': 'mp4',
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        print("🔍 Extracting info...")
        info = ydl.extract_info(url, download=False)
        
        entries = info.get('entries', [info]) if info else []
        entries = [e for e in entries if e]
        
        print(f"📥 Downloading {len(entries)} video(s)...")
        ydl.download([url])
        
        # Process downloaded files
        videos_data = []
        for i, entry in enumerate(entries, 1):
            expected_path = ydl.prepare_filename(entry)
            thumbnail_path = f"{THUMBNAIL_DIR}/youtube_video_{i}.jpg"
            
            create_thumbnail(expected_path, thumbnail_path)
            metadata = get_video_info(expected_path)
            
            videos_data.append({
                'title': entry.get('title', f'Video {i}'),
                'uploader': entry.get('uploader', 'Unknown'),
                'upload_date': entry.get('upload_date', ''),
                'view_count': entry.get('view_count', 0),
                'video_id': entry.get('id', ''),
                'local_path': expected_path,
                'thumbnail_path': thumbnail_path,
                'metadata': metadata
            })
            
            print(f"✓ {entry.get('title', f'Video {i}')} | {metadata['duration']} | {metadata['size_mb']} MB")
    
    save_metadata(videos_data, 'youtube')
    print(f"\n🎉 Downloaded {len(videos_data)} videos!")

def main():
    while True:
        print("\n🎬 VIDEO SCRAPER\n" + "="*30)
        print("1. Website  2. YouTube  3. Exit")
        
        choice = input("Choose (1/2/3): ").strip()
        
        if choice == '1':
            scrape_website()
        elif choice == '2':
            scrape_youtube()
        elif choice == '3':
            print("👋 Goodbye!")
            break

if __name__ == "__main__":
    main()