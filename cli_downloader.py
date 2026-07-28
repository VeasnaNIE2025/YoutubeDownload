"""
YouTube Downloader - CLI Version
កម្មវិធីទាញយកវីដេអូ YouTube តាមរយៈ Command Line (Terminal)
"""

import sys
import os
import shutil

HAS_FFMPEG = shutil.which('ffmpeg') is not None or shutil.which('ffmpeg.exe') is not None

try:
    import yt_dlp
except ImportError:
    print("❌ កំហុស៖ សូមដំឡើង yt-dlp ជាមុនសិនដោយរត់៖ pip install yt-dlp")
    sys.exit(1)


def progress_hook(d):
    if d['status'] == 'downloading':
        total = d.get('total_bytes') or d.get('total_bytes_estimate') or 0
        downloaded = d.get('downloaded_bytes', 0)
        speed = d.get('speed') or 0
        percent = (downloaded / total * 100) if total > 0 else 0
        
        speed_mb = speed / (1024 * 1024) if speed else 0
        down_mb = downloaded / (1024 * 1024)
        total_mb = total / (1024 * 1024)
        
        playlist_index = d.get('info_dict', {}).get('playlist_index')
        n_entries = d.get('info_dict', {}).get('n_entries')
        prefix = f"📜 [បទ {playlist_index}/{n_entries}] " if playlist_index and n_entries else ""
        
        print(f"\r⏬ {prefix}កំពុងទាញយក៖ {percent:.1f}% ({down_mb:.1f} MB / {total_mb:.1f} MB) | ល្បឿន៖ {speed_mb:.2f} MB/s", end="", flush=True)
    elif d['status'] == 'finished':
        print("\n✅ ការទាញយកបានបញ្ចប់! កំពុងរៀបចំឯកសារ...")


def download_youtube_video(url, quality_choice='1', mode_choice='1', output_dir='downloads'):
    os.makedirs(output_dir, exist_ok=True)
    is_single = (mode_choice == '1')
    
    if is_single:
        out_template = os.path.join(output_dir, '%(title)s.%(ext)s')
    else:
        out_template = os.path.join(output_dir, '%(playlist_title)s', '%(playlist_index)s - %(title)s.%(ext)s')
    
    ydl_opts = {
        'outtmpl': out_template,
        'progress_hooks': [progress_hook],
        'quiet': True,
        'noplaylist': is_single,
    }

    if not HAS_FFMPEG:
        print("💡 ចំណាំ៖ ប្រព័ន្ធគ្មាន FFmpeg ឡើយ (កំពុងប្រើប្រាស់ Single-Stream Formats ដើម្បីការពារ Error)")
        if quality_choice == '5': # MP3/Audio
            ydl_opts['format'] = 'bestaudio[ext=m4a]/bestaudio/best'
        elif quality_choice == '2': # 1080p
            ydl_opts['format'] = 'best[height<=1080][ext=mp4]/best[height<=1080]/best'
        elif quality_choice == '3': # 720p
            ydl_opts['format'] = 'best[height<=720][ext=mp4]/best[height<=720]/best'
        elif quality_choice == '4': # 480p
            ydl_opts['format'] = 'best[height<=480][ext=mp4]/best[height<=480]/best'
        else: # Best
            ydl_opts['format'] = 'best[ext=mp4]/best'
    else:
        if quality_choice == '1': # Best
            ydl_opts['format'] = 'bestvideo+bestaudio/best'
        elif quality_choice == '2': # 1080p
            ydl_opts['format'] = 'bestvideo[height<=1080]+bestaudio/best'
        elif quality_choice == '3': # 720p
            ydl_opts['format'] = 'bestvideo[height<=720]+bestaudio/best'
        elif quality_choice == '4': # 480p
            ydl_opts['format'] = 'bestvideo[height<=480]+bestaudio/best'
        elif quality_choice == '5': # MP3 Audio
            ydl_opts['format'] = 'bestaudio/best'
            ydl_opts['postprocessors'] = [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }]
        else:
            ydl_opts['format'] = 'best'

    print(f"\n🔍 កំពុងស្វែងរកព័ត៌មានពី URL: {url}")
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            if info.get('_type') == 'playlist' or 'entries' in info:
                print(f"📜 Playlist: {info.get('title')} ({len(list(info.get('entries', [])))} បទ)")
            else:
                print(f"🎬 ចំណងជើង៖ {info.get('title')}")
                print(f"👤 ប៉ុស្តិ៍ (Channel)៖ {info.get('uploader')}")
            print("--------------------------------------------------")
            ydl.download([url])
            print(f"\n🎉 ជោគជ័យ! ឯកសារត្រូវបានរក្សាទុកនៅ៖ {os.path.abspath(output_dir)}")
    except Exception as e:
        print(f"\n❌ មានបញ្ហាក្នុងការទាញយក៖ {e}")


def main():
    print("==================================================")
    print("      ▶ YouTube Video Downloader (CLI)           ")
    print("==================================================")
    
    if len(sys.argv) > 1:
        url = sys.argv[1]
    else:
        url = input("\n🔗 សូមបញ្ចូល YouTube URL: ").strip()
        
    if not url:
        print("⚠️ URL មិនត្រូវទទេឡើយ!")
        return

    print("\nសូមជ្រើសរើសរបៀបទាញយក (Select Mode):")
    print("1. 🎬 ទាញយកតែ ១បទ នេះប៉ុណ្ណោះ (Single Video)")
    print("2. 📜 ទាញយក Playlist ទាំងមូល (Full Playlist)")
    mode_choice = input("បញ្ចូលលេខជម្រើស (1-2) [Default 1]: ").strip() or '1'

    print("\nសូមជ្រើសរើសគុណភាព (Select Quality):")
    print("1. 🌟 Best Quality (ខ្ពស់បំផុត)")
    print("2. 🎬 1080p Full HD")
    print("3. 🎬 720p HD")
    print("4. 🎬 480p SD")
    print("5. 🎵 MP3 Audio Only (សំឡេងតែប៉ុណ្ណោះ)")
    
    choice = input("បញ្ចូលលេខជម្រើស (1-5) [Default 1]: ").strip() or '1'
    
    download_youtube_video(url, quality_choice=choice, mode_choice=mode_choice)


if __name__ == "__main__":
    main()
