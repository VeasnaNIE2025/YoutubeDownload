# 🎬 កម្មវិធីទាញយកវីដេអូ YouTube (YouTube Video Downloader in Python)

កម្មវិធី Python សម្រាប់ដោនឡូតវីដេអូ ឬចម្រៀង MP3 ពី YouTube ដោយឥតគិតថ្លៃ មានសុវត្ថិភាព ល្បឿនលឿន និងមានចំណុចប្រទាក់អ្នកប្រើប្រាស់ (GUI) ស្អាត Modern គាំទ្រភាសាខ្មែរ។

---

## 🚀 របៀបដំឡើង (Installation)

### 1. ពិនិត្យមើល Python
ត្រូវប្រាកដថាម៉ាស៊ីនរបស់អ្នកបានដំឡើង **Python 3.8+** ឡើងទៅ។ អាចពិនិត្យដោយបើក Terminal/CMD រួចរត់៖
```bash
python --version
```

### 2. ដំឡើងបណ្ណាល័យដែលလိုအပ် (Dependencies)
បើក Command Prompt ឬ Terminal ក្នុង Folder នេះ រួចរត់ពាក្យបញ្ជាខាងក្រោម៖
```bash
pip install -r requirements.txt
```

---

## 💻 របៀបប្រើយ៉ាងងាយស្រួល (Usage)

### ១. ប្រើប្រាស់តាមរយៈ GUI App (មានផ្ទាំងកម្មវិធីស្អាត)
រត់ពាក្យបញ្ជាខាងក្រោមដើម្បីបើកកម្មវិធី Desktop UI៖
```bash
python app.py
```

**របៀបប្រើក្នុង GUI:**
1. បិទភ្ជាប់ (Paste) **YouTube URL** ចូលក្នុងប្រអប់ input។
2. ចុចប៊ូតុង **`🔍 ស្វែងរក (Fetch Info)`** ដើម្បីមើលចំណងជើង, រយៈពេល និងរូប Thumbnail។
3. ជ្រើសរើសគុណភាពវីដេអូ (Best, 1080p, 720p, 480p, ឬ MP3) និងទីតាំងរក្សាទុកឯកសារ។
4. ចុចប៊ូតុង **`⬇️ ចាប់ផ្តើមទាញយក`**។ progress bar នឹងបង្ហាញភាគរយ និងល្បឿន Real-time។

---

### ២. ប្រើប្រាស់តាមរយៈ Command Line (CLI Mode)
ប្រសិនបើអ្នកចូលចិត្តប្រើប្រាស់ Command Line៖
```bash
python cli_downloader.py
```
ឬផ្តល់ URL ផ្ទាល់៖
```bash
python cli_downloader.py "https://www.youtube.com/watch?v=VIDEO_ID"
```

---

## 🛠️ រចនាសម្ព័ន្ធឯកសារ (Project Structure)

```text
download/
├── app.py               # កម្មវិធី GUI ចម្បង (Tkinter Desktop Application)
├── cli_downloader.py   # កម្មវិធី CLI Script សម្រាប់រត់លើ Terminal
├── requirements.txt     # បញ្ជីឈ្មោះ Libraries ដែលត្រូវដំឡើង (yt-dlp, Pillow, requests)
└── README.md            # សៀវភៅណែនាំប្រើប្រាស់
```

---

## 💡 ចំណាំសំខាន់ៗ (Notes & Troubleshooting)
- **ការបម្លែង MP3 (FFmpeg)**: សម្រាប់ទាញយក MP3 ឬបញ្ចូលសំឡេង High Quality 1080p+, ប្រព័ន្ធអាចត្រូវការដំឡើង `ffmpeg` លើ Computer (ប្រសិនបើមិនទាន់មាន វានឹងទាញយកតាមទម្រង់ MP4/M4A ធម្មតា)។
- **yt-dlp Update**: ប្រសិនបើ YouTube មានការផ្លាស់ប្តូរ Code ហើយទាញយកមិនកើត សូមធ្វើបច្ចុប្បន្នភាព `yt-dlp` ដោយរត់៖
  ```bash
  pip install --upgrade yt-dlp
  ```
