"""
video_service.py
------------------
Handles uploaded video/audio files:
- validating file type & size
- saving them safely to disk
- extracting audio from video files (via ffmpeg)
- transcribing audio with OpenAI's Whisper API
- cleaning up temporary files afterwards
"""

import os
import subprocess
import uuid
from werkzeug.utils import secure_filename

from .ai_service import get_client

ALLOWED_EXTENSIONS = {"mp4", "mov", "mkv", "webm", "mp3", "wav", "m4a"}
VIDEO_EXTENSIONS = {"mp4", "mov", "mkv", "webm"}
MAX_FILE_SIZE_MB = 200

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


class UploadError(Exception):
    """Raised for any problem with an uploaded file."""


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def save_upload(file_storage) -> str:
    """Validates and saves an uploaded file. Returns the saved path."""
    if file_storage is None or file_storage.filename == "":
        raise UploadError("No file was selected.")

    filename = secure_filename(file_storage.filename)
    if not allowed_file(filename):
        raise UploadError(
            "Unsupported file type. Please upload MP4, MOV, MKV, WEBM, MP3, WAV, or M4A."
        )

    # Enforce a size limit by streaming and counting bytes.
    file_storage.stream.seek(0, os.SEEK_END)
    size_mb = file_storage.stream.tell() / (1024 * 1024)
    file_storage.stream.seek(0)
    if size_mb > MAX_FILE_SIZE_MB:
        raise UploadError(f"File is too large. Max size is {MAX_FILE_SIZE_MB}MB.")

    unique_name = f"{uuid.uuid4().hex}_{filename}"
    save_path = os.path.join(UPLOAD_DIR, unique_name)
    file_storage.save(save_path)
    return save_path


def extract_audio(video_path: str) -> str:
    """Uses ffmpeg to pull a small MP3 audio track out of a video file."""
    ext = video_path.rsplit(".", 1)[1].lower()
    if ext not in VIDEO_EXTENSIONS:
        return video_path  # already an audio file

    audio_path = video_path.rsplit(".", 1)[0] + "_audio.mp3"
    try:
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", video_path,
                "-vn", "-ac", "1", "-ar", "16000", "-b:a", "64k",
                audio_path,
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        raise UploadError(
            "We couldn't extract audio from this video. Make sure ffmpeg is installed."
        )
    return audio_path


def transcribe_audio(audio_path: str) -> str:
    """Sends the audio file to OpenAI's Whisper transcription endpoint."""
    client = get_client()
    with open(audio_path, "rb") as audio_file:
        result = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
        )
    return result.text


def cleanup_files(*paths):
    for path in paths:
        try:
            if path and os.path.exists(path):
                os.remove(path)
        except OSError:
            pass


def process_upload(file_storage) -> dict:
    """
    Full pipeline: save -> extract audio (if needed) -> transcribe -> cleanup.
    Returns {"title": str, "full_text": str, "segments": []}
    (Uploaded files don't get timestamped segments, so chapters won't be
    available for this input type - only for YouTube links.)
    """
    saved_path = save_upload(file_storage)
    audio_path = None
    try:
        audio_path = extract_audio(saved_path)
        text = transcribe_audio(audio_path)
        if not text or not text.strip():
            raise UploadError("We couldn't detect any speech in this file.")
        return {
            "title": file_storage.filename.rsplit(".", 1)[0],
            "full_text": text.strip(),
            "segments": [],
        }
    finally:
        cleanup_files(saved_path, audio_path if audio_path != saved_path else None)
