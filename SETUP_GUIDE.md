# OmniConvert — Setup Guide

OmniConvert turns PDFs, photos, and videos into clean text/Markdown that's
easy to read or paste into an AI chat (like Claude or ChatGPT) — instead of
uploading the raw file every time.

Everything runs on your own computer. Nothing is uploaded anywhere, and you
don't need to be technical to set this up — just follow each step in order.

This guide is written for **Windows**. If you're on a Mac, let the person
who sent you this know — the steps are slightly different.

---

## Before you start

You'll need to download and install a few free programs. This sounds like
a lot, but each one only takes a couple of minutes, and you only do this
once. Budget about 20–30 minutes total.

---

## Step 1 — Unzip this folder

If you haven't already, right-click the `OmniConvert.zip` file you were
sent → **Extract All** → choose somewhere easy to find, like your Desktop.

You should end up with a folder containing files like `app.py`,
`convert.py`, `requirements.txt`, and a `templates` folder.

---

## Step 2 — Install Python (if you don't already have it)

1. Open **Command Prompt** or **PowerShell** (press `Win`, type
   `PowerShell`, hit Enter)
2. Type: `python --version`
3. If you see something like `Python 3.12.x` → you're set, skip to Step 3.
4. If you get an error, or it opens the Microsoft Store → go to
   https://www.python.org/downloads/ and download the latest version.
   **Important:** during install, tick the box that says **"Add Python to
   PATH"** before clicking Install.

---

## Step 3 — Install three free helper programs

These do the actual file-reading work behind the scenes.

### Tesseract (reads text out of images and scanned PDFs)
1. Download: https://github.com/UB-Mannheim/tesseract/wiki
   (get the latest `.exe` installer)
2. Run the installer and let it finish completely — use the default
   install location.

### Poppler (handles PDF pages)
1. Download: https://github.com/oschwartz10612/poppler-windows/releases
   (get the latest release `.zip`)
2. Right-click the zip → **Extract All** → extract it to `C:\poppler`

### FFmpeg (handles video and audio)
1. Download: https://www.gyan.dev/ffmpeg/builds/ — under "release builds,"
   get the **release essentials** zip
2. Extract it to `C:\ffmpeg`

---

## Step 4 — Add those programs to your PATH

This tells Windows where to find the programs you just installed.

1. Press `Win`, type `environment variables`, open **"Edit the system
   environment variables"**
2. Click **Environment Variables...**
3. In the **top box** ("User variables"), click **Path** → **Edit...**
4. Click **New** and add each of these as a separate line (check your
   actual folder names match — they can vary slightly by version):
   - `C:\Program Files\Tesseract-OCR`
   - `C:\poppler\Library\bin` *(look inside the poppler folder you
     extracted to confirm the exact path — it may be nested one folder
     deeper)*
   - `C:\ffmpeg\<version-folder>\bin` *(again, check the exact folder name
     inside `C:\ffmpeg`)*
5. Click **OK** on every window to save and close them

**Important:** fully close any open PowerShell/Command Prompt windows
after this — they won't see the update until reopened.

---

## Step 5 — Check everything installed correctly

Open a **new** PowerShell window and run each of these one at a time:

```
tesseract --version
pdftoppm -v
ffmpeg -version
```

Each should print version information, not an error. If any of them say
"not recognized," double-check the matching PATH entry from Step 4.

---

## Step 6 — Install the Python packages

In PowerShell, navigate into the OmniConvert folder. For example, if it's
on your Desktop:

```
cd "$env:USERPROFILE\Desktop\OmniConvert"
```

(Adjust the path if you put it somewhere else — and use quotes if the
folder name has spaces in it.)

Then run:

```
pip install -r requirements.txt
```

This downloads everything the program needs — it can take a few minutes.
Wait until it says `Successfully installed...` at the bottom.

---

## Step 7 — Set up the one-click shortcut

1. In the OmniConvert folder, find **`Start OmniConvert.bat`**
2. Right-click it → **Show more options** → **Send to** → **Desktop
   (create shortcut)**
3. Go to your Desktop, find the new shortcut
4. Right-click it → **Properties** → **Shortcut** tab → **Change Icon...**
   → **Browse...** → select **`OmniConvert Icon.ico`** (also included in
   this folder) → **OK** → **Apply** → **OK**
5. (Optional) Rename the shortcut: click it once, press `F2`, type
   `OmniConvert`

You now have a proper icon on your Desktop, same as any other program.

---

## How to use it

1. Double-click the **OmniConvert** shortcut on your Desktop
2. A black window will pop up (this is the program running quietly in the
   background — don't close it while you're using OmniConvert)
3. Your browser will automatically open to a page with a drag-and-drop box
4. Drag in a PDF, photo, or video
5. Wait for it to convert (photos and PDFs are fast; videos take longer —
   give it a minute or two for transcription)
6. Click **Copy markdown**
7. Paste the result into your AI chat, email, or wherever you need it

When you're done, just close the black background window — that shuts the
program down. Open it again any time with the same Desktop shortcut.

---

## A few tips

- **Videos**: for better accuracy, change the "Whisper model" dropdown
  from "base" to "small" before converting — it's slower but much more
  accurate, especially on quieter or older recordings.
- **Scanned/photographed PDFs** are detected automatically — no need to
  do anything special, it figures it out on its own.
- Everything happens on your own computer. Nothing is uploaded to the
  internet, except the optional "Describe images" checkbox, which is off
  by default and requires your own API key to use.

---

## If something goes wrong

Take a screenshot of the error message and send it back to whoever shared
this with you — most setup issues are a quick fix (usually a PATH entry
that needs double-checking).
