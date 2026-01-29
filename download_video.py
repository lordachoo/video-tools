#!/usr/bin/env python3
"""
Video Downloader Script
Downloads videos from URLs using yt-dlp. Supports most video platforms.
Outputs to AVI or MP4 format.
"""

import argparse
import sys
import os
from pathlib import Path

try:
    import yt_dlp
except ImportError:
    print("Error: yt-dlp is not installed. Run: pip install yt-dlp")
    sys.exit(1)


def download_video(url: str, output_dir: str = ".", output_format: str = "mp4", 
                   filename: str = None) -> str:
    """
    Download a video from a URL.
    
    Args:
        url: The video URL to download
        output_dir: Directory to save the video (default: current directory)
        output_format: Output format - 'mp4' or 'avi' (default: mp4)
        filename: Optional custom filename (without extension)
    
    Returns:
        Path to the downloaded file
    """
    output_dir = Path(output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    
    if filename:
        output_template = str(output_dir / f"{filename}.%(ext)s")
    else:
        output_template = str(output_dir / "%(title)s.%(ext)s")
    
    ydl_opts = {
        'outtmpl': output_template,
        'format': 'bestvideo[height<=1080]+bestaudio/best[height<=1080]/best',
        'merge_output_format': output_format,
        'quiet': False,
        'no_warnings': False,
        'progress_hooks': [progress_hook],
        'extractor_args': {'youtube': {'player_client': ['android', 'web']}},
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        },
    }
    
    if output_format == 'avi':
        ydl_opts['postprocessors'] = [{
            'key': 'FFmpegVideoConvertor',
            'preferedformat': 'avi',
        }]
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            if info:
                filename = ydl.prepare_filename(info)
                if output_format == 'avi':
                    filename = Path(filename).with_suffix('.avi')
                print(f"\nDownload complete: {filename}")
                return str(filename)
    except yt_dlp.utils.DownloadError as e:
        print(f"Download error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


def progress_hook(d):
    """Progress callback for download status."""
    if d['status'] == 'downloading':
        percent = d.get('_percent_str', 'N/A')
        speed = d.get('_speed_str', 'N/A')
        eta = d.get('_eta_str', 'N/A')
        print(f"\rDownloading: {percent} at {speed} ETA: {eta}", end='', flush=True)
    elif d['status'] == 'finished':
        print(f"\nDownload finished, processing...")


def main():
    parser = argparse.ArgumentParser(
        description='Download videos from URLs (YouTube, Vimeo, etc.)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s https://www.youtube.com/watch?v=VIDEO_ID
  %(prog)s -f avi -o ~/Videos https://vimeo.com/VIDEO_ID
  %(prog)s -n my_video https://www.youtube.com/watch?v=VIDEO_ID
        """
    )
    parser.add_argument('url', help='Video URL to download')
    parser.add_argument('-o', '--output-dir', default='.', 
                        help='Output directory (default: current directory)')
    parser.add_argument('-f', '--format', choices=['mp4', 'avi'], default='mp4',
                        help='Output format (default: mp4)')
    parser.add_argument('-n', '--name', help='Custom output filename (without extension)')
    
    args = parser.parse_args()
    
    download_video(
        url=args.url,
        output_dir=args.output_dir,
        output_format=args.format,
        filename=args.name
    )


if __name__ == '__main__':
    main()
