You don’t do this directly with raw CMD commands—you use a CLI tool designed for it. The standard approach is **`yt-dlp`** (modern replacement for youtube-dl). It works cleanly from Command Prompt.

---

# 1) Install `yt-dlp` (Windows)

### Option A (recommended – simple)

1. Go to: yt-dlp GitHub release page
2. Download `yt-dlp.exe`
3. Put it in a folder like: `C:\yt-dlp`
4. Add that folder to **System PATH** (optional but useful)

---

### Option B (using Python)

If you have Python installed:

```bash
pip install yt-dlp
```

---

# 2) Download a Single YouTube Video

Open CMD and run:

```bash
yt-dlp "https://www.youtube.com/watch?v=VIDEO_ID"
```

✔ This downloads best available quality by default.

---

# 3) Download Playlist

```bash
yt-dlp "https://www.youtube.com/playlist?list=PLAYLIST_ID"
```

✔ Automatically downloads all videos in the playlist.

---

# 4) Choose Format (MP4, Audio, etc.)

### Download MP4 video:

```bash
yt-dlp -f "bestvideo+bestaudio" "URL"
```

### Download only audio (MP3):

```bash
yt-dlp -x --audio-format mp3 "URL"
```

---

# 5) Save Files in Specific Folder

```bash
yt-dlp -o "C:\Downloads\%(title)s.%(ext)s" "URL"
```

---

# 6) Download Playlist with Organized Folder

```bash
yt-dlp -o "%(playlist)s/%(title)s.%(ext)s" "PLAYLIST_URL"
```

✔ Creates a folder per playlist

---

# 7) Download Subtitles (optional)

```bash
yt-dlp --write-subs --sub-lang en "URL"
```

---

# 8) Update Tool

```bash
yt-dlp -U
```

---

# Important Notes

* Some videos may be restricted or copyrighted → download may fail.
* Respect YouTube’s terms of service.
* For better merging (video+audio), install FFmpeg.

---

# Quick Example

```bash
yt-dlp -f best -o "%(title)s.%(ext)s" "https://www.youtube.com/watch?v=abc123"
```

---


