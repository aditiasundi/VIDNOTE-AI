"""
transcript_service.py
----------------------
Everything related to pulling a transcript out of a YouTube URL:
- parsing/validating the URL
- fetching the video title (via YouTube's public oEmbed endpoint, no API key needed)
- fetching the transcript/captions (via youtube-transcript-api, no API key needed)
"""

import re
import requests
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    TranscriptsDisabled,
    NoTranscriptFound,
    VideoUnavailable,
)

# Pre-compiled regular expressions for YouTube video ID extraction.
# Pre-compiling regexes at module load time avoids redundant re.compile overhead
# on every video ID extraction request.
YOUTUBE_ID_PATTERNS = [
    re.compile(r"(?:youtube\.com\/watch\?v=)([\w-]{11})"),
    re.compile(r"(?:youtu\.be\/)([\w-]{11})"),
    re.compile(r"(?:youtube\.com\/embed\/)([\w-]{11})"),
    re.compile(r"(?:youtube\.com\/shorts\/)([\w-]{11})"),
]
BARE_ID_PATTERN = re.compile(r"[\w-]{11}")


class TranscriptError(Exception):
    """Raised when we can't get a usable transcript for a video."""


def extract_video_id(url: str) -> str | None:
    url = url.strip()
    for pattern in YOUTUBE_ID_PATTERNS:
        match = pattern.search(url)
        if match:
            return match.group(1)
    # Bare 11-character video ID pasted directly
    if BARE_ID_PATTERN.fullmatch(url):
        return url
    return None


def get_video_title(video_id: str) -> str:
    """Best-effort title lookup using YouTube's public oEmbed API."""
    try:
        resp = requests.get(
            "https://www.youtube.com/oembed",
            params={"url": f"https://www.youtube.com/watch?v={video_id}", "format": "json"},
            timeout=8,
        )
        if resp.ok:
            return resp.json().get("title", "Untitled Video")
    except requests.RequestException:
        pass
    return "Untitled Video"


def get_transcript(url: str) -> dict:
    """
    Returns:
    {
        "video_id": str,
        "title": str,
        "full_text": str,
        "segments": [{"start": float, "duration": float, "text": str}, ...]
    }
    Raises TranscriptError with a friendly message on failure.
    """
    video_id = extract_video_id(url)
    if not video_id:
        raise TranscriptError(
            "That doesn't look like a valid YouTube URL. Please check the link and try again."
        )

    try:
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
        try:
            transcript = transcript_list.find_transcript(["en"])
        except NoTranscriptFound:
            # fall back to whatever is available and auto-translate to English if possible
            transcript = next(iter(transcript_list))
            if transcript.is_translatable:
                transcript = transcript.translate("en")
        fetched = transcript.fetch()
    except TranscriptsDisabled:
        raise TranscriptError(
            "Captions are disabled for this video, so VidNote AI can't read it. "
            "Try a different video or upload the file instead."
        )
    except NoTranscriptFound:
        raise TranscriptError(
            "No captions/transcript are available for this video."
        )
    except VideoUnavailable:
        raise TranscriptError(
            "This video is unavailable (private, deleted, or region-locked)."
        )
    except Exception:
        raise TranscriptError(
            "We couldn't process this video. Please check the URL and try again."
        )

    segments = [
        {"start": item["start"], "duration": item["duration"], "text": item["text"]}
        for item in fetched
    ]
    full_text = " ".join(seg["text"] for seg in segments).strip()

    if not full_text:
        raise TranscriptError("The transcript for this video appears to be empty.")

    return {
        "video_id": video_id,
        "title": get_video_title(video_id),
        "full_text": full_text,
        "segments": segments,
    }
