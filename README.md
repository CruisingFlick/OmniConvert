# OmniConvert

Turns PDFs, images, and videos into clean Markdown text — so you (or an LLM
like Claude) can read the content without uploading the raw file, and without
spending extra tokens on file conversion every time.

Runs **entirely on your own computer**. Nothing is uploaded anywhere unless
you turn on the optional "describe images" feature, which calls the Claude
API using your own key.

---

## What it handles

| Input              | What it extracts                                              |
|---------------------|----------------------------------------------------------------|
| PDF                 | Text directly; falls back to OCR automatically for scanned PDFs |
| DOCX / PPTX / XLSX  | Text and structure via Microsoft's `markitdown` library        |
| JPG / PNG / etc.    | Any text in the image (OCR), optionally an AI description      |
| MP4 / MOV / etc.    | Full audio transcript (Whisper) + any on-screen text (OCR)      |

---

## 1. Install system dependencies

These three programs do the heavy lifting under the hood. Install once.

**Windows:**
- Tesseract OCR: https://github.com/UB-Mannheim/tesseract/wiki — install, then add
  the install folder (e.g. `C:\Program Files\Tesseract-OCR`) to your PATH.
- Poppler (for PDF→image): https://github.com/oschwartz10612/poppler-windows/releases
  — unzip, add the `bin` folder to your PATH.
- FFmpeg: https://www.gyan.dev/ffmpeg/builds/ — unzip, add the `bin` folder to PATH.

**Mac (Homebrew):**
```
brew install tesseract poppler ffmpeg
```

**Linux (Debian/Ubuntu):**
```
sudo apt install tesseract-ocr poppler-utils ffmpeg
```

## 2. Install Python dependencies

Requires Python 3.9+.

```
cd omniconvert
pip install -r requirements.txt
```

(First video transcription will also download a small Whisper model file —
this happens automatically and only once per model size.)

## 3. Use it

### Option A — Command line

```
# Single file, prints Markdown to your terminal
python convert.py invoice.pdf

# Save to a file instead
python convert.py invoice.pdf --output invoice.md

# Whole folder at once, combined into one Markdown file
python convert.py ./job_photos --output job_photos.md

# Video, with a more accurate (slower) transcription model
python convert.py site_walkthrough.mp4 --whisper-model small
```

Then just open the `.md` file and paste its contents into your chat with
Claude — no file upload needed, and far fewer tokens spent than uploading
a raw image, scanned PDF, or video.

### Option B — Web UI (drag and drop)

```
python app.py
```

Open **http://localhost:5000**, drag a file into the box, and click
**Copy markdown** when it's done. Paste straight into chat.

## 4. Optional: AI image descriptions

OCR only pulls out *text* from an image. If you want a plain-language
description of a photo (e.g. "a damaged switchboard with scorch marks
around the breaker"), set your own Anthropic API key as an environment
variable first:

**Mac/Linux:**
```
export ANTHROPIC_API_KEY=your-key-here
```

**Windows (PowerShell):**
```
$env:ANTHROPIC_API_KEY="your-key-here"
```

Then use `--describe-images` on the CLI, or tick the checkbox in the web UI.
This is the only feature in this tool that calls out to the internet — skip
it entirely if you want everything fully offline.

## Notes

- Whisper transcription runs on CPU by default and can be slow on long
  videos. Start with `--whisper-model tiny` or `base` for speed, step up to
  `small`/`medium` when accuracy matters more than speed.
- Scanned/photographed PDFs are detected automatically (if normal text
  extraction comes back nearly empty, it falls back to OCR per page).
- Everything stays on your machine except the optional image-description
  feature above.
