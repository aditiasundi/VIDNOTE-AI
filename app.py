"""
VidNote AI - Flask backend
----------------------------
Turns YouTube links or uploaded video/audio files into AI-generated
study material: summaries, notes, key points, quizzes, flashcards,
chapters and translations.

Run with:  python app.py
"""

import os
import uuid
import traceback

from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

from services import ai_service, transcript_service, video_service
from services.transcript_service import TranscriptError
from services.video_service import UploadError

load_dotenv()

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 220 * 1024 * 1024  # ~220MB hard cap at the Flask layer

# ---------------------------------------------------------------------------
# In-memory "job store".
#
# Each processed video gets a job_id. We keep its transcript (and any AI
# content generated so far) in this dictionary so the dashboard can request
# each study-material tab lazily instead of generating everything up front.
#
# This is intentionally simple for a learning project: it lives in memory,
# so it resets whenever the server restarts and isn't shared across multiple
# server processes. See README "Future Improvements" for how to graduate
# this to a real database.
# ---------------------------------------------------------------------------
JOBS = {}


def make_job(title, full_text, segments):
    job_id = uuid.uuid4().hex
    JOBS[job_id] = {
        "title": title,
        "full_text": full_text,
        "segments": segments,
        "cache": {},
    }
    return job_id


def get_job_or_error(job_id):
    job = JOBS.get(job_id)
    if not job:
        return None, (jsonify(error="This session has expired. Please process the video again."), 404)
    return job, None


# ---------------------------------------------------------------------------
# Page routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


# ---------------------------------------------------------------------------
# Processing routes (Step 1: turn input into a transcript + job_id)
# ---------------------------------------------------------------------------

@app.route("/api/process/youtube", methods=["POST"])
def process_youtube():
    data = request.get_json(silent=True) or {}
    url = (data.get("url") or "").strip()
    if not url:
        return jsonify(error="Please paste a YouTube link."), 400

    try:
        result = transcript_service.get_transcript(url)
    except TranscriptError as e:
        return jsonify(error=str(e)), 400
    except Exception:
        traceback.print_exc()
        return jsonify(error="Oops! We couldn't process this video. Please check the URL and try again."), 500

    job_id = make_job(result["title"], result["full_text"], result["segments"])
    return jsonify(
        job_id=job_id,
        title=result["title"],
        source="youtube",
        has_timestamps=len(result["segments"]) > 0,
        word_count=len(result["full_text"].split()),
    )


@app.route("/api/process/upload", methods=["POST"])
def process_upload():
    file_storage = request.files.get("file")
    try:
        result = video_service.process_upload(file_storage)
    except UploadError as e:
        return jsonify(error=str(e)), 400
    except Exception:
        traceback.print_exc()
        return jsonify(error="Oops! We couldn't process this file. Please try again."), 500

    job_id = make_job(result["title"], result["full_text"], result["segments"])
    return jsonify(
        job_id=job_id,
        title=result["title"],
        source="upload",
        has_timestamps=False,
        word_count=len(result["full_text"].split()),
    )


# ---------------------------------------------------------------------------
# Generation routes (Step 2: lazily generate each study-material tab)
# ---------------------------------------------------------------------------

GENERATORS = {
    "summary": lambda job: ai_service.generate_summary(job["full_text"]),
    "notes": lambda job: ai_service.generate_notes(job["full_text"]),
    "keypoints": lambda job: {"key_points": ai_service.generate_key_points(job["full_text"])},
    "quiz": lambda job: {"questions": ai_service.generate_quiz(job["full_text"])},
    "flashcards": lambda job: {"flashcards": ai_service.generate_flashcards(job["full_text"])},
    "chapters": lambda job: {"chapters": ai_service.generate_chapters(job["segments"])},
}


@app.route("/api/generate/<job_id>/<content_type>", methods=["POST"])
def generate_content(job_id, content_type):
    job, err = get_job_or_error(job_id)
    if err:
        return err

    if content_type not in GENERATORS:
        return jsonify(error="Unknown content type requested."), 400

    if content_type in job["cache"]:
        return jsonify(job["cache"][content_type])

    try:
        content = GENERATORS[content_type](job)
    except RuntimeError as e:
        # e.g. missing API key
        return jsonify(error=str(e)), 500
    except Exception:
        traceback.print_exc()
        return jsonify(error="The AI couldn't generate this content. Please try again."), 500

    job["cache"][content_type] = content
    return jsonify(content)


@app.route("/api/transcript/<job_id>", methods=["GET"])
def get_transcript_text(job_id):
    job, err = get_job_or_error(job_id)
    if err:
        return err
    return jsonify(title=job["title"], full_text=job["full_text"], segments=job["segments"])


@app.route("/api/translate/<job_id>/<content_type>", methods=["POST"])
def translate_content(job_id, content_type):
    job, err = get_job_or_error(job_id)
    if err:
        return err

    data = request.get_json(silent=True) or {}
    target_lang = data.get("lang", "en")

    if content_type not in GENERATORS:
        return jsonify(error="Unknown content type requested."), 400

    # Make sure we have the English content first (from cache or fresh).
    base_content = job["cache"].get(content_type)
    if base_content is None:
        try:
            base_content = GENERATORS[content_type](job)
        except Exception:
            traceback.print_exc()
            return jsonify(error="The AI couldn't generate this content. Please try again."), 500
        job["cache"][content_type] = base_content

    cache_key = f"{content_type}::{target_lang}"
    if cache_key in job["cache"]:
        return jsonify(job["cache"][cache_key])

    try:
        translated = ai_service.translate_content(base_content, target_lang)
    except Exception:
        traceback.print_exc()
        return jsonify(error="Translation failed. Please try again."), 500

    job["cache"][cache_key] = translated
    return jsonify(translated)


# ---------------------------------------------------------------------------
# Error handlers
# ---------------------------------------------------------------------------

@app.errorhandler(413)
def too_large(e):
    return jsonify(error="File is too large to upload."), 413


@app.errorhandler(404)
def not_found(e):
    return jsonify(error="Not found."), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify(error="Something went wrong on our end. Please try again."), 500


if __name__ == "__main__":
    debug_mode = os.environ.get("FLASK_DEBUG", "true").lower() == "true"
    app.run(debug=debug_mode, port=int(os.environ.get("PORT", 5000)))
