"""
YouTube Video Downloader Application
កម្មវិធីទាញយកវីដេអូ YouTube ដោយប្រើប្រាស់ Python និង yt-dlp
"""

import sys
import os
import threading
import io
import time
import shutil
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

# Check if ffmpeg is available on the system path
HAS_FFMPEG = shutil.which('ffmpeg') is not None or shutil.which('ffmpeg.exe') is not None

# Try importing dependencies with helpful error advice
try:
    import yt_dlp
except ImportError:
    messagebox.showerror(
        "កំហុស (Error)",
        "សូមដំឡើង yt-dlp ជាមុនសិន ដោយរត់៖\npip install yt-dlp Pillow requests"
    )
    sys.exit(1)

try:
    from PIL import Image, ImageTk
    import requests
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


class YouTubeDownloaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("YouTube Downloader - កម្មវិធីទាញយកវីដេអូ YouTube")
        self.root.geometry("860x750")
        self.root.minsize(800, 680)
        
        # Apply dark theme styling
        self.bg_color = "#181825"
        self.card_bg = "#1e1e2e"
        self.card_border = "#313244"
        self.accent_color = "#f38ba8"  # YouTube Red accent
        self.accent_hover = "#eb7493"
        self.blue_accent = "#89b4fa"
        self.green_accent = "#a6e3a1"
        self.yellow_accent = "#f9e2af"
        self.text_primary = "#cdd6f4"
        self.text_secondary = "#a6adc8"
        self.entry_bg = "#313244"
        
        self.root.configure(bg=self.bg_color)
        
        # Default download folder (User's Downloads directory)
        self.download_dir = os.path.join(os.path.expanduser("~"), "Downloads")
        if not os.path.exists(self.download_dir):
            self.download_dir = os.getcwd()
            
        self.current_video_info = None
        self.is_downloading = False
        
        self.create_widgets()
        
    def create_widgets(self):
        # ------------------ Header ------------------
        header_frame = tk.Frame(self.root, bg=self.card_bg, pady=12, padx=20)
        header_frame.pack(fill="x", side="top")
        
        header_left = tk.Frame(header_frame, bg=self.card_bg)
        header_left.pack(side="left")
        
        title_label = tk.Label(
            header_left, 
            text="▶ YouTube Video Downloader", 
            font=("Segoe UI", 18, "bold"), 
            fg=self.accent_color, 
            bg=self.card_bg
        )
        title_label.pack(anchor="w")
        
        subtitle_label = tk.Label(
            header_left, 
            text="កម្មវិធីទាញយកវីដេអូ និងចម្រៀង MP3 ពី YouTube ដោយងាយស្រួល និងលឿនរហ័ស", 
            font=("Khmer OS Battambang", 10), 
            fg=self.text_secondary, 
            bg=self.card_bg
        )
        subtitle_label.pack(anchor="w", pady=(2, 0))
        
        # FFmpeg status badge on header right
        ffmpeg_status = "✅ FFmpeg Ready" if HAS_FFMPEG else "⚠️ Single-Stream Mode (No FFmpeg)"
        ffmpeg_color = self.green_accent if HAS_FFMPEG else self.yellow_accent
        
        ffmpeg_lbl = tk.Label(
            header_frame,
            text=ffmpeg_status,
            font=("Segoe UI", 9, "bold"),
            fg=ffmpeg_color,
            bg=self.entry_bg,
            padx=10,
            pady=4
        )
        ffmpeg_lbl.pack(side="right", anchor="center")

        # Main Container
        main_container = tk.Frame(self.root, bg=self.bg_color, padx=20, pady=12)
        main_container.pack(fill="both", expand=True)
        
        # ------------------ Section 1: URL Input ------------------
        input_card = tk.LabelFrame(
            main_container, 
            text=" 🔗 ភ្ជាប់តំណភ្ជាប់ (YouTube URL) ", 
            font=("Khmer OS Battambang", 11, "bold"), 
            fg=self.blue_accent, 
            bg=self.card_bg, 
            padx=15, 
            pady=12,
            relief="groove",
            bd=1
        )
        input_card.pack(fill="x", pady=(0, 12))
        
        url_frame = tk.Frame(input_card, bg=self.card_bg)
        url_frame.pack(fill="x")
        
        self.url_entry = tk.Entry(
            url_frame, 
            font=("Segoe UI", 11), 
            bg=self.entry_bg, 
            fg=self.text_primary, 
            insertbackground=self.text_primary,
            relief="flat",
            bd=5
        )
        self.url_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.url_entry.focus_set()
        
        # Paste Button
        paste_btn = tk.Button(
            url_frame, 
            text="បិទភ្ជាប់ (Paste)", 
            font=("Khmer OS Battambang", 10, "bold"), 
            bg="#45475a", 
            fg="white", 
            activebackground="#585b70",
            activeforeground="white",
            relief="flat",
            padx=12,
            pady=4,
            cursor="hand2",
            command=self.paste_url
        )
        paste_btn.pack(side="right", padx=(0, 8))
        
        # Fetch Info Button
        self.fetch_btn = tk.Button(
            url_frame, 
            text="🔍 ស្វែងរក (Fetch Info)", 
            font=("Khmer OS Battambang", 10, "bold"), 
            bg=self.blue_accent, 
            fg="#11111b", 
            activebackground="#74c7ec",
            activeforeground="#11111b",
            relief="flat",
            padx=15,
            pady=4,
            cursor="hand2",
            command=self.start_fetch_info
        )
        self.fetch_btn.pack(side="right")
        
        # ------------------ Section 2: Video Info Preview Card ------------------
        self.info_card = tk.LabelFrame(
            main_container, 
            text=" 📺 ព័ត៌មានវីដេអូ (Video Details) ", 
            font=("Khmer OS Battambang", 11, "bold"), 
            fg=self.green_accent, 
            bg=self.card_bg, 
            padx=15, 
            pady=10,
            relief="groove",
            bd=1
        )
        self.info_card.pack(fill="x", pady=(0, 12))
        
        # Inner layout for Thumbnail & Specs
        info_inner = tk.Frame(self.info_card, bg=self.card_bg)
        info_inner.pack(fill="x")
        
        # Thumbnail Label
        self.thumb_label = tk.Label(
            info_inner, 
            text="[ រូបភាព Thumbnail ]", 
            font=("Khmer OS Battambang", 9), 
            bg=self.entry_bg, 
            fg=self.text_secondary,
            width=20,
            height=5
        )
        self.thumb_label.pack(side="left", padx=(0, 15))
        
        # Video Specs Details Frame
        specs_frame = tk.Frame(info_inner, bg=self.card_bg)
        specs_frame.pack(side="left", fill="both", expand=True)
        
        self.title_lbl = tk.Label(
            specs_frame, 
            text="ចំណងជើង៖ (សូមបញ្ចូល URL និងចុច 'ស្វែងរក')", 
            font=("Segoe UI", 10, "bold"), 
            fg=self.text_primary, 
            bg=self.card_bg,
            anchor="w",
            justify="left",
            wraplength=480
        )
        self.title_lbl.pack(anchor="w", fill="x", pady=(0, 4))
        
        self.channel_lbl = tk.Label(
            specs_frame, 
            text="ប៉ុស្តិ៍ (Channel)៖ -", 
            font=("Segoe UI", 10), 
            fg=self.text_secondary, 
            bg=self.card_bg,
            anchor="w"
        )
        self.channel_lbl.pack(anchor="w", pady=(0, 2))
        
        self.duration_lbl = tk.Label(
            specs_frame, 
            text="រយៈពេល (Duration)៖ -", 
            font=("Segoe UI", 10), 
            fg=self.text_secondary, 
            bg=self.card_bg,
            anchor="w"
        )
        self.duration_lbl.pack(anchor="w", pady=(0, 2))
        
        # ------------------ Section 3: Download Settings ------------------
        settings_card = tk.LabelFrame(
            main_container, 
            text=" ⚙️ ជម្រើសទាញយក (Download Settings) ", 
            font=("Khmer OS Battambang", 11, "bold"), 
            fg=self.accent_color, 
            bg=self.card_bg, 
            padx=15, 
            pady=10,
            relief="groove",
            bd=1
        )
        settings_card.pack(fill="x", pady=(0, 12))

        # Playlist vs Single Mode Selection Row
        scope_frame = tk.Frame(settings_card, bg=self.card_bg)
        scope_frame.pack(fill="x", pady=(0, 8))

        tk.Label(
            scope_frame, 
            text="របៀបទាញយក (Mode)៖", 
            font=("Khmer OS Battambang", 10, "bold"), 
            fg=self.text_primary, 
            bg=self.card_bg
        ).pack(side="left", padx=(0, 10))

        self.playlist_mode_var = tk.StringVar(value="single") # "single" or "playlist"

        rb_single = tk.Radiobutton(
            scope_frame,
            text="🎬 តែ ១បទ នេះប៉ុណ្ណោះ (Single Video)",
            variable=self.playlist_mode_var,
            value="single",
            font=("Khmer OS Battambang", 10),
            bg=self.card_bg,
            fg=self.green_accent,
            selectcolor=self.entry_bg,
            activebackground=self.card_bg,
            activeforeground=self.green_accent,
            cursor="hand2"
        )
        rb_single.pack(side="left", padx=(0, 15))

        rb_playlist = tk.Radiobutton(
            scope_frame,
            text="📜 ទាញយក Playlist ទាំងមូល (Full Playlist)",
            variable=self.playlist_mode_var,
            value="playlist",
            font=("Khmer OS Battambang", 10),
            bg=self.card_bg,
            fg=self.yellow_accent,
            selectcolor=self.entry_bg,
            activebackground=self.card_bg,
            activeforeground=self.yellow_accent,
            cursor="hand2"
        )
        rb_playlist.pack(side="left")

        # Quality Selector Row
        quality_frame = tk.Frame(settings_card, bg=self.card_bg)
        quality_frame.pack(fill="x", pady=(0, 8))
        
        tk.Label(
            quality_frame, 
            text="គុណភាពវីដេអូ/សំឡេង (Quality)៖", 
            font=("Khmer OS Battambang", 10), 
            fg=self.text_primary, 
            bg=self.card_bg
        ).pack(side="left", padx=(0, 10))
        
        self.quality_var = tk.StringVar(value="best")
        self.quality_options = {
            "🌟 គុណភាពខ្ពស់បំផុត (Best Quality)": "best",
            "🎬 1080p Full HD Video": "1080p",
            "🎬 720p HD Video": "720p",
            "🎬 480p / 360p SD Video": "480p",
            "🎵 សំឡេង MP3 / Audio": "mp3"
        }
        
        quality_cb = ttk.Combobox(
            quality_frame, 
            textvariable=self.quality_var, 
            values=list(self.quality_options.keys()), 
            state="readonly",
            font=("Khmer OS Battambang", 10),
            width=36
        )
        quality_cb.current(0)
        quality_cb.pack(side="left")
        
        # Folder Path Row
        folder_frame = tk.Frame(settings_card, bg=self.card_bg)
        folder_frame.pack(fill="x")
        
        tk.Label(
            folder_frame, 
            text="ទីតាំងរក្សាទុក (Save To)៖", 
            font=("Khmer OS Battambang", 10), 
            fg=self.text_primary, 
            bg=self.card_bg
        ).pack(side="left", padx=(0, 10))
        
        self.folder_entry = tk.Entry(
            folder_frame, 
            font=("Segoe UI", 10), 
            bg=self.entry_bg, 
            fg=self.text_primary, 
            relief="flat",
            bd=4
        )
        self.folder_entry.insert(0, self.download_dir)
        self.folder_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        browse_btn = tk.Button(
            folder_frame, 
            text="ជ្រើសរើសទូ (Browse...)", 
            font=("Khmer OS Battambang", 9), 
            bg="#45475a", 
            fg="white", 
            activebackground="#585b70",
            activeforeground="white",
            relief="flat",
            padx=10,
            pady=2,
            cursor="hand2",
            command=self.browse_folder
        )
        browse_btn.pack(side="right")
        
        # ------------------ Section 4: Action & Prominent Progress Card ------------------
        # Start Download Button
        self.download_btn = tk.Button(
            main_container, 
            text="⬇️ ចាប់ផ្តើមទាញយក (Start Download)", 
            font=("Khmer OS Battambang", 12, "bold"), 
            bg=self.accent_color, 
            fg="#11111b", 
            activebackground=self.accent_hover,
            activeforeground="#11111b",
            relief="flat",
            pady=8,
            cursor="hand2",
            command=self.start_download
        )
        self.download_btn.pack(fill="x", pady=(0, 12))

        # Dedicated Progress Card Box
        progress_card = tk.LabelFrame(
            main_container,
            text=" 📊 របារដំណើរការទាញយក (Download Progress) ",
            font=("Khmer OS Battambang", 11, "bold"),
            fg=self.yellow_accent,
            bg=self.card_bg,
            padx=15,
            pady=10,
            relief="groove",
            bd=1
        )
        progress_card.pack(fill="x")

        # Top status info in progress card
        progress_top_frame = tk.Frame(progress_card, bg=self.card_bg)
        progress_top_frame.pack(fill="x", pady=(0, 5))

        self.status_lbl = tk.Label(
            progress_top_frame, 
            text="ស្ថានភាព៖ រង់ចាំតំណភ្ជាប់...", 
            font=("Khmer OS Battambang", 10, "bold"), 
            fg=self.text_secondary, 
            bg=self.card_bg,
            anchor="w"
        )
        self.status_lbl.pack(side="left")

        self.percent_lbl = tk.Label(
            progress_top_frame,
            text="0%",
            font=("Segoe UI", 12, "bold"),
            fg=self.green_accent,
            bg=self.card_bg,
            anchor="e"
        )
        self.percent_lbl.pack(side="right")

        # Highly Visible Custom Canvas Progress Bar
        self.canvas_bg_color = "#313244"
        self.canvas_fill_color = "#f38ba8" # YouTube Red glowing accent
        
        self.progress_canvas = tk.Canvas(
            progress_card,
            height=22,
            bg=self.canvas_bg_color,
            highlightthickness=1,
            highlightbackground="#45475a",
            bd=0
        )
        self.progress_canvas.pack(fill="x", pady=(2, 6))
        
        # Initial empty rectangle on canvas
        self.progress_rect = self.progress_canvas.create_rectangle(
            0, 0, 0, 22,
            fill=self.canvas_fill_color,
            width=0
        )

        # Bottom info row in progress card (Size, Speed, ETA)
        progress_bottom_frame = tk.Frame(progress_card, bg=self.card_bg)
        progress_bottom_frame.pack(fill="x")

        self.size_lbl = tk.Label(
            progress_bottom_frame,
            text="💾 ទំហំ៖ 0 MB / 0 MB",
            font=("Segoe UI", 10),
            fg=self.text_secondary,
            bg=self.card_bg,
            anchor="w"
        )
        self.size_lbl.pack(side="left")

        self.speed_lbl = tk.Label(
            progress_bottom_frame, 
            text="⚡ ល្បឿន៖ 0 KB/s | នៅសល់៖ -", 
            font=("Segoe UI", 10, "bold"), 
            fg=self.blue_accent, 
            bg=self.card_bg,
            anchor="e"
        )
        self.speed_lbl.pack(side="right")

    # ------------------ Helper Methods ------------------
    def paste_url(self):
        try:
            clipboard_text = self.root.clipboard_get().strip()
            if clipboard_text:
                self.url_entry.delete(0, tk.END)
                self.url_entry.insert(0, clipboard_text)
                
                # Auto detect playlist parameter
                if "list=" in clipboard_text:
                    self.playlist_mode_var.set("playlist")
        except Exception:
            pass

    def browse_folder(self):
        chosen = filedialog.askdirectory(initialdir=self.download_dir)
        if chosen:
            self.download_dir = chosen
            self.folder_entry.delete(0, tk.END)
            self.folder_entry.insert(0, chosen)

    def set_status(self, text, color=None):
        self.status_lbl.config(text=text)
        if color:
            self.status_lbl.config(fg=color)

    def update_canvas_progress(self, percent):
        self.root.update_idletasks()
        canvas_width = self.progress_canvas.winfo_width()
        if canvas_width < 10:
            canvas_width = 750
        
        fill_width = int((percent / 100.0) * canvas_width)
        self.progress_canvas.coords(self.progress_rect, 0, 0, fill_width, 22)
        self.percent_lbl.config(text=f"{percent:.1f}%")

    # ------------------ Fetch Info Logic ------------------
    def start_fetch_info(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("ការរំលឹក", "សូមបញ្ចូល YouTube URL ជាមុនសិន!")
            return
            
        self.fetch_btn.config(state="disabled")
        self.set_status("🔄 កំពុងទាញយកព័ត៌មានវីដេអូ...", self.blue_accent)
        
        is_single = (self.playlist_mode_var.get() == "single")
        
        # Threading for non-blocking GUI
        threading.Thread(target=self._fetch_info_thread, args=(url, is_single), daemon=True).start()

    def _fetch_info_thread(self, url, is_single):
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'skip_download': True,
            'noplaylist': is_single,
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                self.current_video_info = info
                
                # Check if info is a playlist
                if info.get('_type') == 'playlist' or 'entries' in info:
                    playlist_title = info.get('title', 'Playlist')
                    entries = list(info.get('entries', []))
                    count = len(entries)
                    
                    title = f"📜 Playlist: {playlist_title} ({count} បទ)"
                    channel = info.get('uploader', 'Multiple Channels')
                    dur_str = "Playlist (ច្រើនបទ)"
                    thumbnail_url = entries[0].get('thumbnail') if entries and entries[0] else None
                else:
                    title = info.get('title', 'Unknown Title')
                    channel = info.get('uploader', 'Unknown Channel')
                    duration_sec = info.get('duration', 0)
                    
                    # Format duration
                    m, s = divmod(duration_sec, 60)
                    h, m = divmod(m, 60)
                    dur_str = f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"
                    thumbnail_url = info.get('thumbnail')
                
                # Update UI on main thread
                self.root.after(0, self._update_video_info_ui, title, channel, dur_str, thumbnail_url)
                
        except Exception as e:
            error_msg = str(e)
            self.root.after(0, self._handle_fetch_error, error_msg)

    def _update_video_info_ui(self, title, channel, duration, thumbnail_url):
        self.title_lbl.config(text=f"ចំណងជើង៖ {title}")
        self.channel_lbl.config(text=f"ប៉ុស្តិ៍ (Channel)៖ {channel}")
        self.duration_lbl.config(text=f"រយៈពេល (Duration)៖ {duration}")
        self.set_status("✅ ទាញយកព័ត៌មានបានជោគជ័យ!", self.green_accent)
        self.fetch_btn.config(state="normal")
        
        # Download Thumbnail asynchronously if PIL is installed
        if PIL_AVAILABLE and thumbnail_url:
            threading.Thread(target=self._load_thumbnail, args=(thumbnail_url,), daemon=True).start()

    def _load_thumbnail(self, url):
        try:
            resp = requests.get(url, timeout=5)
            img_data = resp.content
            img = Image.open(io.BytesIO(img_data))
            img = img.resize((140, 90), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            
            # Keep reference to photo
            self.root.after(0, lambda: self._display_thumb(photo))
        except Exception:
            pass

    def _display_thumb(self, photo):
        self.thumb_label.config(image=photo, text="", width=140, height=90)
        self.thumb_label.image = photo

    def _handle_fetch_error(self, err):
        self.fetch_btn.config(state="normal")
        self.set_status("❌ បរាជ័យក្នុងការស្វែងរក URL!", self.accent_color)
        messagebox.showerror("កំហុស (Error)", f"មិនអាចទាញយកព័ត៌មានវីដេអូបានទេ៖\n{err}")

    # ------------------ Download Logic ------------------
    def start_download(self):
        if self.is_downloading:
            messagebox.showinfo("ព័ត៌មាន", "កម្មវិធីកំពុងដំណើរការទាញយក ៖ សូមរង់ចាំ!")
            return
            
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("ការរំលឹក", "សូមបញ្ចូល YouTube URL ជាមុនសិន!")
            return
            
        target_dir = self.folder_entry.get().strip()
        if not os.path.exists(target_dir):
            try:
                os.makedirs(target_dir, exist_ok=True)
            except Exception as e:
                messagebox.showerror("កំហុស", f"មិនអាចបង្កើត Folders បានទេ៖ {e}")
                return

        selected_label = self.quality_var.get()
        quality_code = self.quality_options.get(selected_label, "best")
        is_single = (self.playlist_mode_var.get() == "single")
        
        self.is_downloading = True
        self.download_btn.config(state="disabled", text="⏳ កំពុងទាញយក...")
        self.update_canvas_progress(0)
        
        mode_text = "តែ ១បទ" if is_single else "Playlist ទាំងមូល"
        self.set_status(f"🚀 កំពុងរៀបចំទាញយក ({mode_text})...", self.blue_accent)
        self.size_lbl.config(text="💾 ទំហំ៖ 0 MB / 0 MB")
        self.speed_lbl.config(text="⚡ ល្បឿន៖ 0 KB/s")
        
        # Run download in separate thread
        threading.Thread(
            target=self._download_thread, 
            args=(url, target_dir, quality_code, is_single), 
            daemon=True
        ).start()

    def _download_thread(self, url, save_path, quality, is_single):
        if is_single:
            out_template = os.path.join(save_path, '%(title)s.%(ext)s')
        else:
            out_template = os.path.join(save_path, '%(playlist_title)s', '%(playlist_index)s - %(title)s.%(ext)s')
        
        ydl_opts = {
            'outtmpl': out_template,
            'progress_hooks': [self._progress_hook],
            'quiet': True,
            'no_warnings': True,
            'noplaylist': is_single,
        }

        # Handle format selection safely based on FFmpeg availability
        if not HAS_FFMPEG:
            # Single-stream format options (video + audio combined in single file) to prevent FFmpeg merge error
            if quality == "mp3":
                ydl_opts['format'] = 'bestaudio[ext=m4a]/bestaudio/best'
            elif quality == "1080p":
                ydl_opts['format'] = 'best[height<=1080][ext=mp4]/best[height<=1080]/best'
            elif quality == "720p":
                ydl_opts['format'] = 'best[height<=720][ext=mp4]/best[height<=720]/best'
            elif quality == "480p":
                ydl_opts['format'] = 'best[height<=480][ext=mp4]/best[height<=480]/best'
            else: # Best
                ydl_opts['format'] = 'best[ext=mp4]/best'
        else:
            # Multi-format merging when FFmpeg is present
            if quality == "mp3":
                ydl_opts['format'] = 'bestaudio/best'
                ydl_opts['postprocessors'] = [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }]
            elif quality == "1080p":
                ydl_opts['format'] = 'bestvideo[height<=1080]+bestaudio/best[height<=1080]/best'
            elif quality == "720p":
                ydl_opts['format'] = 'bestvideo[height<=720]+bestaudio/best[height<=720]/best'
            elif quality == "480p":
                ydl_opts['format'] = 'bestvideo[height<=480]+bestaudio/best[height<=480]/best'
            else: # Best
                ydl_opts['format'] = 'bestvideo+bestaudio/best'

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
                
            self.root.after(0, self._on_download_complete)
        except Exception as e:
            error_str = str(e)
            self.root.after(0, self._on_download_error, error_str)

    def _progress_hook(self, d):
        if d['status'] == 'downloading':
            total = d.get('total_bytes') or d.get('total_bytes_estimate') or 0
            downloaded = d.get('downloaded_bytes', 0)
            speed = d.get('speed') or 0
            eta = d.get('eta') or 0
            
            percentage = (downloaded / total * 100.0) if total > 0 else 0.0
                
            # Speed formatting
            if speed > 1024 * 1024:
                speed_str = f"{speed / (1024 * 1024):.1f} MB/s"
            elif speed > 1024:
                speed_str = f"{speed / 1024:.1f} KB/s"
            else:
                speed_str = f"{speed:.0f} B/s"
                
            # Size formatting
            down_mb = downloaded / (1024 * 1024)
            total_mb = total / (1024 * 1024)
            size_str = f"💾 ទំហំ៖ {down_mb:.1f} MB / {total_mb:.1f} MB"
            
            eta_str = f"{eta}s" if eta else "-"
            speed_full_str = f"⚡ ល្បឿន៖ {speed_str} | នៅសល់៖ {eta_str}"
            
            # Check if downloading playlist items
            playlist_index = d.get('info_dict', {}).get('playlist_index')
            n_entries = d.get('info_dict', {}).get('n_entries')
            
            if playlist_index and n_entries:
                status_text = f"📜 កំពុងទាញយកបទទី {playlist_index}/{n_entries}..."
            else:
                status_text = "⏬ កំពុងដំណើរការទាញយក..."
            
            self.root.after(0, self._update_progress_ui, percentage, size_str, speed_full_str, status_text)

    def _update_progress_ui(self, percent, size_str, speed_str, status_text):
        self.update_canvas_progress(percent)
        self.set_status(status_text, self.blue_accent)
        self.size_lbl.config(text=size_str)
        self.speed_lbl.config(text=speed_str)

    def _on_download_complete(self):
        self.is_downloading = False
        self.update_canvas_progress(100)
        self.download_btn.config(state="normal", text="⬇️ ចាប់ផ្តើមទាញយក (Start Download)")
        self.set_status("🎉 ទាញយកបានជោគជ័យ ១០០%!", self.green_accent)
        
        messagebox.showinfo(
            "ជោគជ័យ (Success)", 
            f"ការទាញយកវីដេអូត្រូវបានបញ្ចប់ដោយជោគជ័យ!\n\nទីតាំង៖ {self.folder_entry.get()}"
        )

    def _on_download_error(self, err):
        self.is_downloading = False
        self.download_btn.config(state="normal", text="⬇️ ចាប់ផ្តើមទាញយក (Start Download)")
        self.set_status("❌ ការទាញយកបានបរាជ័យ!", self.accent_color)
        
        messagebox.showerror(
            "កំហុសក្នុងការទាញយក (Download Error)", 
            f"បរាជ័យក្នុងការទាញយកវីដេអូ៖\n\n{err}"
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = YouTubeDownloaderApp(root)
    root.mainloop()
