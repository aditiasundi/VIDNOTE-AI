"""
ai_service.py
--------------
Handles every call to the OpenAI API: summaries, notes, key points,
quiz questions, flashcards, chapter suggestions and translation.

All functions take plain text (a transcript) in and return plain
Python data structures (str, list, dict) out, so the rest of the app
never has to know anything about prompts or the OpenAI SDK.
"""

import os
import json
from openai import OpenAI

# The OpenAI client automatically reads OPENAI_API_KEY from the
# environment. Never hardcode a key here.
_client = None


def get_client():
    """Lazily create the OpenAI client so importing this module never
    fails just because the API key hasn't been set yet."""
    global _client
    if _client is None:
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "OPENAI_API_KEY is not set. Add it to your .env file."
            )
        _client = OpenAI(api_key=api_key)
    return _client


CHAT_MODEL = os.environ.get("OPENAI_CHAT_MODEL", "gpt-4o-mini")

# Keep prompts well within the model's context window. Roughly 4
# characters per token, so ~45,000 characters leaves comfortable room
# for the model's own response.
MAX_TRANSCRIPT_CHARS = 45000


def _trim(text: str) -> str:
    if len(text) <= MAX_TRANSCRIPT_CHARS:
        return text
    return text[:MAX_TRANSCRIPT_CHARS] + "\n\n[Transcript truncated for length]"


def _chat_json(system_prompt: str, user_prompt: str) -> dict:
    """Call the chat model and force a JSON object back."""
    client = get_client()
    response = client.chat.completions.create(
        model=CHAT_MODEL,
        temperature=0.4,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    raw = response.choices[0].message.content
    return json.loads(raw)


def _chat_text(system_prompt: str, user_prompt: str) -> str:
    client = get_client()
    response = client.chat.completions.create(
        model=CHAT_MODEL,
        temperature=0.4,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    return response.choices[0].message.content.strip()


def generate_summary(transcript: str) -> dict:
    """Returns {"short_summary": str, "detailed_summary": str}"""
    system = (
        "You are VidNote AI, a study assistant that summarizes educational "
        "video transcripts for students. Be accurate, clear and concise."
    )
    user = f"""Read the transcript below and produce two summaries.

Return ONLY a JSON object with this exact shape:
{{
  "short_summary": "a tight 2-4 sentence summary of the whole video",
  "detailed_summary": "a thorough multi-paragraph summary covering all main ideas, written in plain paragraphs (no markdown headers)"
}}

TRANSCRIPT:
{_trim(transcript)}"""
    return _chat_json(system, user)


def generate_notes(transcript: str) -> dict:
    """Returns {"title": str, "sections": [{"heading": str, "subpoints": [str], "definitions": [{"term": str, "definition": str}]}]}"""
    system = (
        "You are VidNote AI. You turn video transcripts into well-structured "
        "study notes with clear headings, bullet points and definitions of "
        "key terms, the way a top student would write them."
    )
    user = f"""Create structured study notes from this transcript.

Return ONLY a JSON object with this exact shape:
{{
  "title": "a short descriptive title for the notes",
  "sections": [
    {{
      "heading": "section heading",
      "subpoints": ["bullet point 1", "bullet point 2"],
      "definitions": [{{"term": "word or phrase", "definition": "clear definition"}}]
    }}
  ]
}}

Include 3-8 sections depending on how much content the transcript has.
Only add "definitions" entries when the transcript actually introduces a term worth defining; otherwise return an empty list for that section.

TRANSCRIPT:
{_trim(transcript)}"""
    return _chat_json(system, user)


def generate_key_points(transcript: str) -> list:
    """Returns a list of {"point": str, "explanation": str}"""
    system = (
        "You are VidNote AI. You extract the most important, exam-relevant "
        "concepts from a video transcript."
    )
    user = f"""Extract the most important key points from this transcript.

Return ONLY a JSON object: {{"key_points": [{{"point": "short statement of the concept", "explanation": "1-2 sentence explanation"}}]}}

Include between 5 and 12 key points, ordered by importance.

TRANSCRIPT:
{_trim(transcript)}"""
    data = _chat_json(system, user)
    return data.get("key_points", [])


def generate_quiz(transcript: str, num_questions: int = 8) -> list:
    """Returns a list of {"question": str, "options": [str,str,str,str], "correct_index": int, "explanation": str}"""
    system = (
        "You are VidNote AI. You write fair, well-written multiple-choice "
        "quiz questions that test understanding of a video's content."
    )
    user = f"""Create {num_questions} multiple-choice quiz questions based on this transcript.

Return ONLY a JSON object: {{"questions": [{{"question": "...", "options": ["A", "B", "C", "D"], "correct_index": 0, "explanation": "why this answer is correct"}}]}}

Rules:
- Exactly 4 options per question.
- correct_index is the 0-based index of the right option.
- Vary which index is correct across questions; don't always make it 0.
- Questions should cover different parts of the transcript, not just the beginning.

TRANSCRIPT:
{_trim(transcript)}"""
    data = _chat_json(system, user)
    return data.get("questions", [])


def generate_flashcards(transcript: str, num_cards: int = 12) -> list:
    """Returns a list of {"front": str, "back": str}"""
    system = (
        "You are VidNote AI. You create concise flashcards (question/answer "
        "or term/definition pairs) that help a student revise a video's content."
    )
    user = f"""Create {num_cards} flashcards from this transcript.

Return ONLY a JSON object: {{"flashcards": [{{"front": "question or term", "back": "answer or definition"}}]}}

Keep each side short enough to fit on a card (front under 15 words, back under 40 words).

TRANSCRIPT:
{_trim(transcript)}"""
    data = _chat_json(system, user)
    return data.get("flashcards", [])


def generate_chapters(transcript_segments: list) -> list:
    """
    transcript_segments: list of {"start": float (seconds), "text": str}
    Returns a list of {"timestamp": "MM:SS", "title": str, "description": str}
    Only meaningful when we have timestamped segments (YouTube transcripts).
    """
    if not transcript_segments:
        return []

    # PERFORMANCE OPTIMIZATION: Stop formatting and building transcript lines early
    # if the length of the timestamped text exceeds MAX_TRANSCRIPT_CHARS.
    # This reduces time complexity from O(N) to O(K) where K is the number of
    # segments that actually fit the prompt window (saving CPU & memory overhead for long videos).
    lines = []
    current_length = 0
    truncated = False
    for seg in transcript_segments:
        mins = int(seg["start"] // 60)
        secs = int(seg["start"] % 60)
        line = f"[{mins:02d}:{secs:02d}] {seg['text']}"
        # Account for the newline separator that joins lines
        line_length = len(line) + (1 if lines else 0)
        if current_length + line_length > MAX_TRANSCRIPT_CHARS:
            truncated = True
            break
        lines.append(line)
        current_length += line_length

    timestamped_text = "\n".join(lines)
    if truncated:
        timestamped_text += "\n\n[Transcript truncated for length]"

    system = (
        "You are VidNote AI. You divide a timestamped video transcript into "
        "logical chapters, choosing sensible timestamps that mark real topic changes."
    )
    user = f"""Below is a transcript where each line is prefixed with its timestamp [MM:SS].
Divide the video into 4-10 chapters.

Return ONLY a JSON object: {{"chapters": [{{"timestamp": "MM:SS", "title": "short chapter title", "description": "one sentence describing this chapter"}}]}}

Use timestamps that actually appear in (or are very close to) the transcript below.

TRANSCRIPT:
{timestamped_text}"""
    data = _chat_json(system, user)
    return data.get("chapters", [])


LANGUAGE_NAMES = {
    "en": "English",
    "kn": "Kannada",
    "hi": "Hindi",
    "ta": "Tamil",
    "te": "Telugu",
    "ml": "Malayalam",
}


def translate_content(payload: dict, target_lang: str) -> dict:
    """
    Translate a JSON-serializable payload (e.g. the notes or summary dict)
    into the target language while preserving its exact structure.
    """
    lang_name = LANGUAGE_NAMES.get(target_lang, target_lang)
    if target_lang == "en":
        return payload

    system = (
        "You are a professional translator for an education app. Translate "
        "all human-readable text values in the given JSON into the requested "
        "language. Keep the JSON structure, all keys, and any numeric or "
        "boolean values exactly the same - only translate string values that "
        "are natural language content."
    )
    user = f"""Translate all text values in this JSON object into {lang_name}.
Return ONLY the translated JSON object with the identical structure.

JSON:
{json.dumps(payload, ensure_ascii=False)}"""
    return _chat_json(system, user)
