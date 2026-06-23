#!/usr/bin/env python3
"""
OmniConvert - Convert images, videos, and PDFs (and other docs) into clean
Markdown/text, so you can hand the .md file to an LLM instead of the raw file.

Usage:
    python convert.py myfile.pdf
    python convert.py myfolder/ --output combined.md
    python convert.py photo.jpg --describe-images
    python convert.py clip.mp4 --whisper-model small
"""

import argparse
import os
import sys
from pathlib import Path

SUPPORTED_DOC_EXT = {".pdf", ".docx", ".pptx", ".xlsx", ".html", ".csv", ".json", ".xml", ".txt"}
SUPPORTED_IMG_EXT = {".jpg", ".jpeg", ".png", ".heic", ".bmp", ".tiff", ".gif", ".webp"}
SUPPORTED_VIDEO_EXT = {".mp4", ".mov", ".mkv", ".avi", ".webm"}


def log(msg):
    print(f"[omniconvert] {msg}", file=sys.stderr)


# ---------------------------------------------------------------------------
# Document conversion (markitdown)
# ---------------------------------------------------------------------------

def convert_document(path: Path) -> str:
    try:
        from markitdown import MarkItDown
    except ImportError:
        log("markitdown not installed. Run: pip install markitdown")
        return f"[ERROR: markitdown not installed, could not convert {path.name}]"

    md = MarkItDown()
    result = md.convert(str(path))
    text = (result.text_content or "").strip()

    # If markitdown produced almost nothing (common with scanned PDFs), fall back to OCR
    if path.suffix.lower() == ".pdf" and len(text) < 50:
        log(f"{path.name}: markitdown extracted very little text, falling back to OCR per page")
        ocr_text = ocr_pdf(path)
        if ocr_text.strip():
            return ocr_text

    return text


def ocr_pdf(path: Path) -> str:
    try:
        from pdf2image import convert_from_path
        import pytesseract
    except ImportError:
        log("OCR fallback needs: pip install pdf2image pytesseract  (and poppler + tesseract installed on your system)")
        return ""

    pages = convert_from_path(str(path), dpi=200)
    chunks = []
    for i, page in enumerate(pages, start=1):
        text = pytesseract.image_to_string(page)
        chunks.append(f"## Page {i}\n\n{text.strip()}")
    return "\n\n".join(chunks)


# ---------------------------------------------------------------------------
# Image conversion (OCR + optional AI description)
# ---------------------------------------------------------------------------

def convert_image(path: Path, describe: bool = False) -> str:
    import pytesseract
    from PIL import Image

    try:
        img = Image.open(path)
    except Exception as e:
        return f"[ERROR opening image {path.name}: {e}]"

    text = pytesseract.image_to_string(img).strip()

    parts = [f"# Image: {path.name}"]
    if text:
        parts.append("## Extracted text (OCR)\n\n" + text)
    else:
        parts.append("_No text detected via OCR._")

    if describe:
        desc = describe_image_with_claude(path)
        if desc:
            parts.append("## AI description\n\n" + desc)

    return "\n\n".join(parts)


def describe_image_with_claude(path: Path) -> str:
    """Optional: describe image content using the Anthropic API.
    Requires ANTHROPIC_API_KEY set as an environment variable on YOUR machine.
    Never put a key directly in this file."""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        log("Skipping AI description: ANTHROPIC_API_KEY not set in environment.")
        return ""

    try:
        import base64
        import anthropic
    except ImportError:
        log("AI description needs: pip install anthropic")
        return ""

    media_type_map = {
        ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
        ".png": "image/png", ".gif": "image/gif", ".webp": "image/webp",
    }
    ext = path.suffix.lower()
    media_type = media_type_map.get(ext, "image/jpeg")

    with open(path, "rb") as f:
        b64 = base64.standard_b64encode(f.read()).decode("utf-8")

    client = anthropic.Anthropic(api_key=api_key)
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=500,
        messages=[{
            "role": "user",
            "content": [
                {"type": "image", "source": {"type": "base64", "media_type": media_type, "data": b64}},
                {"type": "text", "text": "Describe this image factually and concisely, including any diagrams, layouts, or technical details visible."}
            ]
        }]
    )
    return "".join(block.text for block in response.content if block.type == "text")


# ---------------------------------------------------------------------------
# Video conversion (audio transcription + key-frame OCR)
# ---------------------------------------------------------------------------

def convert_video(path: Path, whisper_model: str = "base", frame_every_sec: int = 30) -> str:
    parts = [f"# Video: {path.name}"]

    transcript = transcribe_video_audio(path, whisper_model)
    if transcript:
        parts.append("## Audio transcript\n\n" + transcript)
    else:
        parts.append("_No audio transcript available._")

    frame_text = extract_and_ocr_frames(path, frame_every_sec)
    if frame_text:
        parts.append("## Text visible in frames (OCR)\n\n" + frame_text)

    return "\n\n".join(parts)


def transcribe_video_audio(path: Path, model_size: str) -> str:
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        log("Transcription needs: pip install faster-whisper")
        return ""

    log(f"Transcribing {path.name} with whisper '{model_size}' model (this can take a while on CPU)...")
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(str(path))
    lines = [seg.text.strip() for seg in segments]
    return "\n".join(lines)


def extract_and_ocr_frames(path: Path, every_sec: int) -> str:
    try:
        import cv2
        import pytesseract
    except ImportError:
        log("Frame OCR needs: pip install opencv-python pytesseract")
        return ""

    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    frame_interval = int(fps * every_sec) or int(fps) or 1

    chunks = []
    frame_idx = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        if frame_idx % frame_interval == 0:
            text = pytesseract.image_to_string(frame).strip()
            if text:
                t_sec = frame_idx / fps
                chunks.append(f"**[{t_sec:.0f}s]**\n{text}")
        frame_idx += 1
    cap.release()
    return "\n\n".join(chunks)


# ---------------------------------------------------------------------------
# Dispatcher
# ---------------------------------------------------------------------------

def convert_file(path: Path, describe_images=False, whisper_model="base") -> str:
    ext = path.suffix.lower()
    log(f"Converting {path.name} ...")

    if ext in SUPPORTED_IMG_EXT:
        return convert_image(path, describe=describe_images)
    elif ext in SUPPORTED_VIDEO_EXT:
        return convert_video(path, whisper_model=whisper_model)
    elif ext in SUPPORTED_DOC_EXT:
        return convert_document(path)
    else:
        return f"[Unsupported file type: {path.name}]"


def gather_files(input_path: Path):
    if input_path.is_file():
        return [input_path]
    files = []
    allowed = SUPPORTED_IMG_EXT | SUPPORTED_VIDEO_EXT | SUPPORTED_DOC_EXT
    for root, _, filenames in os.walk(input_path):
        for fn in filenames:
            p = Path(root) / fn
            if p.suffix.lower() in allowed:
                files.append(p)
    return sorted(files)


def main():
    parser = argparse.ArgumentParser(description="Convert files to Markdown for LLM use.")
    parser.add_argument("input", help="File or folder to convert")
    parser.add_argument("--output", "-o", default=None, help="Output .md file (default: prints to stdout)")
    parser.add_argument("--describe-images", action="store_true",
                         help="Use Claude API to describe image content (needs ANTHROPIC_API_KEY env var)")
    parser.add_argument("--whisper-model", default="base",
                         help="Whisper model size for video transcription: tiny/base/small/medium/large")
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        log(f"Input not found: {input_path}")
        sys.exit(1)

    files = gather_files(input_path)
    if not files:
        log("No supported files found.")
        sys.exit(1)

    sections = []
    for f in files:
        try:
            md_text = convert_file(f, describe_images=args.describe_images, whisper_model=args.whisper_model)
        except Exception as e:
            md_text = f"[ERROR converting {f.name}: {e}]"
        sections.append(f"---\n\n# {f.name}\n\n{md_text}")

    full_md = "\n\n".join(sections)

    if args.output:
        Path(args.output).write_text(full_md, encoding="utf-8")
        log(f"Wrote output to {args.output}")
    else:
        print(full_md)


if __name__ == "__main__":
    main()
