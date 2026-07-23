"""
Basic tests for VidNote AI.

Run with:  pytest
(These tests don't call the real OpenAI API, so they work without an
API key. They check routing, validation, and error handling.)
"""

import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from app import app
from services import transcript_service, video_service


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


# ---------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------

def test_homepage_loads(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"VidNote" in resp.data


def test_dashboard_loads(client):
    resp = client.get("/dashboard")
    assert resp.status_code == 200
    assert b"Process Video" in resp.data


def test_404_page(client):
    resp = client.get("/this-route-does-not-exist")
    assert resp.status_code == 404


# ---------------------------------------------------------------------
# YouTube URL validation
# ---------------------------------------------------------------------

@pytest.mark.parametrize("url,expected_id", [
    ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ"),
    ("https://youtu.be/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
    ("https://www.youtube.com/shorts/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
    ("dQw4w9WgXcQ", "dQw4w9WgXcQ"),
    ("not a real url", None),
    ("https://example.com/watch?v=123", None),
])
def test_extract_video_id(url, expected_id):
    assert transcript_service.extract_video_id(url) == expected_id


def test_process_youtube_requires_url(client):
    resp = client.post("/api/process/youtube", json={"url": ""})
    assert resp.status_code == 400
    assert "error" in resp.get_json()


def test_process_youtube_invalid_url(client):
    resp = client.post("/api/process/youtube", json={"url": "not-a-youtube-link"})
    assert resp.status_code == 400
    assert "error" in resp.get_json()


# ---------------------------------------------------------------------
# File upload validation
# ---------------------------------------------------------------------

def test_upload_rejects_missing_file(client):
    resp = client.post("/api/process/upload", data={})
    assert resp.status_code == 400
    assert "error" in resp.get_json()


def test_upload_rejects_unsupported_type(client):
    data = {"file": (io.BytesIO(b"not really a video"), "notes.txt")}
    resp = client.post("/api/process/upload", data=data, content_type="multipart/form-data")
    assert resp.status_code == 400
    assert "error" in resp.get_json()


def test_allowed_file_extensions():
    assert video_service.allowed_file("lecture.mp4")
    assert video_service.allowed_file("audio.MP3")
    assert not video_service.allowed_file("essay.docx")
    assert not video_service.allowed_file("noextension")


# ---------------------------------------------------------------------
# Job store behaviour (unknown job id)
# ---------------------------------------------------------------------

def test_generate_unknown_job_returns_404(client):
    resp = client.post("/api/generate/does-not-exist/summary")
    assert resp.status_code == 404


def test_generate_unknown_content_type(client):
    # Even for a made-up job id, unknown content types should be rejected
    # the same way once a job exists; here we confirm the 404 path first.
    resp = client.post("/api/generate/does-not-exist/not-a-real-type")
    assert resp.status_code == 404
