from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from purffle_shorts import crosspost, notify, youtube
from purffle_shorts.nexus import bundle_from, due, render
from purffle_shorts.nexus_queue import LEASE_SECONDS, Queue

EXAMPLES = Path(__file__).resolve().parents[1] / "examples" / "nexus"


def test_schedule_claim_recovery_and_fencing(tmp_path):
    path = tmp_path / "nexus.sqlite3"
    queue = Queue(path)
    bundle = {"sample": "Vênus"}
    release = due("2026-12-06T12:00:00-03:00")
    assert release == due("2026-12-06T15:00:00Z")
    job_id = queue.enqueue(bundle, release)
    assert job_id == queue.enqueue(bundle, release + 3600)
    assert queue.claim(release - 1) is None
    with ThreadPoolExecutor(2) as pool:
        claimed = [job for job in pool.map(lambda _: Queue(path).claim(release), range(2)) if job]
    first, = claimed
    assert first["id"] == job_id
    second = Queue(path).claim(release + LEASE_SECONDS)
    assert second["attempt"] == 2
    assert not queue.finish(first, release + LEASE_SECONDS, output="stale")
    assert queue.finish(second, release + LEASE_SECONDS + 1, error="ffmpeg")
    assert queue.claim(release + LEASE_SECONDS + 120) is None
    third = queue.claim(release + LEASE_SECONDS + 121)
    assert queue.finish(third, release + LEASE_SECONDS + 122, error="ffmpeg")
    report = queue.status()
    assert report["jobs"][0]["state"] == "failed"
    assert [e["event"] for e in report["events"]] == [
        "enqueued", "claimed", "expired", "claimed", "pending", "claimed", "failed",
    ]


    queue.retry(job_id, release + LEASE_SECONDS + 123)
    assert queue.claim(release + LEASE_SECONDS + 123)["attempt"] == 1


def test_simulation_never_calls_platform(tmp_path, monkeypatch):
    from purffle_shorts import nexus

    def no_contact(*args, **kwargs):
        pytest.fail("O worker em simulação tentou acessar uma plataforma")

    for module, functions in (
        (youtube, ("upload", "upload_captions", "service", "get_credentials")),
        (crosspost, ("publish",)),
    ):
        for fn in functions:
            monkeypatch.setattr(module, fn, no_contact)
    original_notify = notify.send

    def no_webhook(settings, *args, **kwargs):
        assert not settings.notify_webhook
        original_notify(settings, *args, **kwargs)

    monkeypatch.setattr(notify, "send", no_webhook)
    monkeypatch.setenv("UPLOAD", "true")
    monkeypatch.setenv("NOTIFY_WEBHOOK", "https://example.com/webhook")
    monkeypatch.setenv("PUBLISH_TO", "instagram,youtube")

    def fake_make(self, *, script, upload):
        from purffle_shorts.pipeline import Result

        assert upload is False
        assert self.s.offline and not self.s.tts_fallback
        folder = tmp_path / "artifacts"
        folder.mkdir()
        video = folder / "short.mp4"
        video.touch()
        (folder / "captions.srt").write_text("00:00:00,000 --> 00:00:01,000", encoding="utf-8")
        nexus.write_json(folder / "metadata.json", {
            "voice": "system:pt-BR", "language": "pt-BR", "title": script.title, "description": script.description,
            "tags": [], "category_id": "27", "timing": "estimated",
        })
        return Result(True, folder=folder, video=video)

    monkeypatch.setattr(nexus.Studio, "make", fake_make)
    monkeypatch.setattr(nexus.ffmpeg, "probe", lambda _: {
        "has_audio": True, "has_video": True, "width": 540, "height": 960, "duration": 42,
    })
    monkeypatch.setattr(nexus.ffmpeg, "loudness", lambda _: -14)
    queue = Queue(tmp_path / "nexus.sqlite3")
    queue.enqueue(bundle_from(EXAMPLES / "venus.json", EXAMPLES / "illustrations"), 0)
    folder = render(tmp_path / "run", queue.claim(1))
    report = nexus.read_json(folder / "nexus.json")
    assert report["state"] == "simulated"
    assert report["youtube"]["video_id"] is None and report["youtube"]["metrics"] is None
    assert report["youtube"]["request_body"]["status"]["privacyStatus"] == "private"
    assert "science.nasa.gov" in report["youtube"]["request_body"]["snippet"]["description"]
