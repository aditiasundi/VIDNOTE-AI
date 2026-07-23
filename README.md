# VidNote AI

Turn any video into smart notes with AI. Paste a YouTube link, or upload a video/audio file, and get an instant study kit: summaries, structured notes, key points, a quiz, flashcards, chapters, and the full transcript — all downloadable, all translatable.

## Overview

VidNote AI is a full-stack study assistant built with Flask and the OpenAI API. Students spend hours pausing lecture videos to take notes — VidNote AI reads the whole video for you and turns it into material you can actually revise from.

**Input →** YouTube URL or an uploaded MP4 / MOV / MKV / WEBM / MP3 / WAV / M4A file
**Output →** Summary · Smart Notes · Key Points · Quiz · Flashcards · Chapters · Transcript

## Demo

_Add your deployed demo link here once you have one, e.g. `https://your-deployment-url.com`._

## Screenshots

_Add screenshots here after you run the app locally, e.g.:_

```
docs/screenshots/landing-page.png
docs/screenshots/dashboard.png
docs/screenshots/results.png
```

## Features

- 📝 **AI Summarizer** — short and detailed summaries of the video
- 📚 **Smart Notes** — structured notes with headings, bullet points, and definitions
- 💡 **Key Points** — the most important, exam-relevant concepts
- 🧩 **AI Quiz Generator** — interactive multiple-choice quiz with instant scoring
- 🃏 **Flashcards** — flip-to-reveal cards for quick revision
- ⏱️ **Video Chapters** — automatic timestamps for YouTube videos with captions
- 🌍 **Multi-Language Support** — translate notes/summaries into English, Kannada, Hindi, Tamil, Telugu, or Malayalam
- 🔊 **Text-to-Speech** — listen to any tab using the browser's built-in voice (no paid API needed)
- ⬇️ **Copy & Download** — copy any section or download it as a `.txt` file
- 📱 **Fully Responsive** — works on desktop, tablet, and mobile

## Tech Stack

| Layer            | Technology                                              |
|-------------------|----------------------------------------------------------|
| Frontend          | HTML, CSS, vanilla JavaScript                            |
| Backend           | Python, Flask                                             |
| AI                | OpenAI API (`gpt-4o-mini` for text, `whisper-1` for audio) |
| YouTube transcripts | `youtube-transcript-api`                                |
| Audio extraction  | `ffmpeg` (for uploaded video files)                       |
| Text-to-speech    | Browser Web Speech API (free, no backend needed)          |

## Project Structure

```
VidNote-AI/
│
├── app.py                     # Flask app & all routes
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── LICENSE
│
├── templates/
│   ├── index.html             # Landing page
│   └── dashboard.html         # Main app (upload → process → results)
│
├── static/
│   ├── css/style.css
│   ├── js/script.js
│   └── assets/
│
├── services/
│   ├── ai_service.py          # All OpenAI calls (summary, notes, quiz, etc.)
│   ├── transcript_service.py  # YouTube URL parsing + transcript fetching
│   └── video_service.py       # File upload validation + audio transcription
│
├── tests/
│   └── test_app.py
│
└── uploads/                   # Temporary storage for uploaded files (auto-cleaned)
```

## Installation

These steps assume **Windows** and that you have [Python 3.10+](https://www.python.org/downloads/) and [Git](https://git-scm.com/downloads) installed. You'll also need [ffmpeg](https://www.gyan.dev/ffmpeg/builds/) installed and added to your PATH if you want to process uploaded video files (YouTube links don't need it).

```bash
git clone YOUR_REPOSITORY_URL
cd VidNote-AI

python -m venv venv

venv\Scripts\activate

pip install -r requirements.txt
```

> On macOS/Linux, activate the virtual environment with `source venv/bin/activate` instead.

### Setting up your `.env` file

1. In the project folder, find the file called `.env.example`.
2. Make a copy of it and rename the copy to exactly `.env`.
3. Open `.env` in VS Code and replace the placeholder with your real OpenAI API key:

   ```
   OPENAI_API_KEY=sk-your-real-key-here
   ```

   Get a key from [platform.openai.com/api-keys](https://platform.openai.com/api-keys). Never share this key or commit it to GitHub — `.gitignore` already excludes `.env` for you.

### Running the app

```bash
python app.py
```

Then open your browser to **http://127.0.0.1:5000**.

## Usage

1. Open VidNote AI in your browser.
2. On the dashboard, either paste a YouTube URL or upload a video/audio file.
3. Click **Process Video** / **Upload & Process** and watch the processing screen.
4. Once ready, browse the tabs: Summary, Smart Notes, Key Points, Quiz, Flashcards, Chapters, Transcript.
5. Take the interactive quiz — VidNote AI scores it for you instantly.
6. Click any flashcard to flip it.
7. Use **Listen** to hear a tab read aloud, **Copy** to copy it, or **Download** to save it as a `.txt` file.
8. Switch the language dropdown to translate the current tab.
9. Click **New Video** to start over.

## Known Limitations (Good to Know)

- **Job storage is in-memory.** Processed videos live in the server's memory while it's running. Restarting the server clears them — that's fine for local/portfolio use, but a real deployment should use a database (see below).
- **Chapters only work for YouTube videos with captions**, since uploaded files don't carry per-second timing information.
- **Uploading video files requires ffmpeg** to be installed on your machine, since it's used to extract the audio track before transcription.
- **Translation quality** depends on the underlying AI model; for critical use, always double check translated study material.

## Future Improvements

- User accounts & authentication
- Saved notes tied to a real database (PostgreSQL/MongoDB)
- Cloud storage for uploaded files
- More languages
- A dedicated mobile app
- A conversational AI voice assistant for Q&A on the video
- Collaborative study rooms (shared notes/quizzes with classmates)

---

## HOW TO RUN VIDNOTE AI IN VS CODE — STEP BY STEP

1. **Install prerequisites** — [Python 3.10+](https://www.python.org/downloads/), [VS Code](https://code.visualstudio.com/), and [Git](https://git-scm.com/downloads). While installing Python on Windows, check the box that says "Add Python to PATH".
2. **Get the project files** — either `git clone YOUR_REPOSITORY_URL` in a terminal, or download/extract the ZIP, into a folder such as `C:\Projects\VidNote-AI`.
3. **Open the folder in VS Code** — `File → Open Folder…` and select `VidNote-AI`.
4. **Open a terminal in VS Code** — `Terminal → New Terminal`. It should already be inside the `VidNote-AI` folder.
5. **Create a virtual environment**:
   ```bash
   python -m venv venv
   ```
6. **Activate it**:
   ```bash
   venv\Scripts\activate
   ```
   You'll see `(venv)` appear at the start of the terminal line — that means it worked.
7. **Install the dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
8. **Create your `.env` file** — copy `.env.example`, rename the copy to `.env`, and paste in your real `OPENAI_API_KEY` (see the Installation section above).
9. **Run the app**:
   ```bash
   python app.py
   ```
10. **Open the app** — VS Code's terminal will show something like `Running on http://127.0.0.1:5000`. Ctrl+click that link, or paste it into your browser.
11. **Stop the app** anytime with `Ctrl + C` in the terminal.

## HOW TO UPLOAD VIDNOTE AI TO GITHUB — STEP BY STEP

1. **Create a GitHub account** if you don't have one, at [github.com](https://github.com).
2. **Create a new repository** — click the `+` icon (top right) → `New repository`. Name it `VidNote-AI`, leave it public or private as you prefer, and **don't** initialize it with a README (you already have one).
3. **Open a terminal in your project folder** (VS Code's terminal is fine) and check `.env` is NOT tracked:
   ```bash
   git status
   ```
   You should not see `.env` listed — `.gitignore` already excludes it.
4. **Initialize git** (skip this step if you used `git clone` earlier):
   ```bash
   git init
   ```
5. **Stage and commit your files**:
   ```bash
   git add .
   git commit -m "Initial commit: VidNote AI"
   ```
6. **Connect your local project to the GitHub repository** (replace the URL with the one GitHub gave you after step 2):
   ```bash
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/VidNote-AI.git
   git push -u origin main
   ```
7. **Refresh your GitHub repository page** — your files should now appear there.
8. **Double-check `.env` is not on GitHub.** If you ever accidentally commit it, immediately rotate/regenerate your OpenAI API key from the OpenAI dashboard, since it's now compromised.

## Testing

Run the included test suite (doesn't require an OpenAI API key):

```bash
pip install pytest
pytest
```

It checks that the homepage and dashboard load, that YouTube URLs are validated correctly, that unsupported file uploads are rejected, and that unknown jobs return a friendly 404 instead of crashing.

## License

This project is licensed under the [MIT License](LICENSE).
