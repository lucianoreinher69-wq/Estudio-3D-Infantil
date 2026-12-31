import json
from pathlib import Path

import pytest

from worker import _duration_frames, _find_video, _mode_config, _set_node_input, generate_video


def sample_workflow():
    return {"12": {"class_type": "CLIPTextEncode", "inputs": {"text": "old prompt"}}}


def test_set_node_input_updates_existing_input():
    workflow = sample_workflow()
    _set_node_input(workflow, "12.text", "A cute 3D character dancing")
    assert workflow["12"]["inputs"]["text"] == "A cute 3D character dancing"


def test_set_node_input_ignores_empty_mapping():
    workflow = sample_workflow()
    _set_node_input(workflow, "", "ignored")
    assert workflow["12"]["inputs"]["text"] == "old prompt"


@pytest.mark.parametrize("setting", ["12", "missing.text", "12.missing"])
def test_set_node_input_rejects_invalid_mapping(setting):
    with pytest.raises(ValueError):
        _set_node_input(sample_workflow(), setting, "value")


def test_find_video_returns_mp4_from_comfy_history():
    history = {"outputs": {"90": {"videos": [
        {"filename": "render.mp4", "subfolder": "", "type": "output"}
    ]}}}
    assert _find_video(history)["filename"] == "render.mp4"


def test_find_video_ignores_non_mp4_outputs():
    history = {"outputs": {"90": {"gifs": [
        {"filename": "preview.webm", "subfolder": "", "type": "output"}
    ]}}}
    assert _find_video(history) is None


def test_find_video_handles_empty_history():
    assert _find_video({}) is None


def test_find_video_rejects_missing_filename():
    assert _find_video({"outputs": {"1": {"videos": [{}]}}}) is None

from fastapi import HTTPException
from app import _assert_active_lease


def test_active_lease_allows_assigned_worker(monkeypatch):
    import app
    monkeypatch.setattr(app.time, "time", lambda: 100)
    _assert_active_lease({"status": "running", "worker_id": "w1", "lease_until": 101}, "w1")


@pytest.mark.parametrize("data,worker_id", [
    ({"status": "queued", "worker_id": None, "lease_until": 200}, "w1"),
    ({"status": "running", "worker_id": "w2", "lease_until": 200}, "w1"),
    ({"status": "running", "worker_id": "w1", "lease_until": 100}, "w1"),
    ({"status": "running", "worker_id": "w1", "lease_until": None}, "w1"),
])
def test_active_lease_rejects_wrong_worker_or_expired_lease(monkeypatch, data, worker_id):
    import app
    monkeypatch.setattr(app.time, "time", lambda: 100)
    with pytest.raises(HTTPException) as exc:
        _assert_active_lease(data, worker_id)
    assert exc.value.status_code == 403

@pytest.mark.parametrize("seconds,expected", [(2, 49), (5, 121), (8, 193), (10, 241)])
def test_duration_frames_uses_fps_and_inclusive_first_frame(seconds, expected):
    assert _duration_frames(seconds, fps=24, offset=1) == expected


def test_duration_frames_rejects_invalid_configuration():
    with pytest.raises(ValueError):
        _duration_frames(8, fps=0, offset=1)

def test_official_hunyuan_i2v_source_has_expected_active_nodes():
    engine_root = Path(__file__).resolve().parents[1]
    source_path = engine_root / "config" / "hunyuanvideo15_i2v_720p.source.json"
    workflow = json.loads(source_path.read_text(encoding="utf-8"))
    active = {str(node["id"]): node for node in workflow["nodes"] if node.get("mode", 0) == 0}

    assert active["44"]["type"] == "CLIPTextEncode"
    assert active["93"]["type"] == "CLIPTextEncode"
    assert active["80"]["type"] == "LoadImage"
    assert active["78"]["type"] == "HunyuanVideo15ImageToVideo"
    assert active["102"]["type"] == "SaveVideo"
    assert active["78"]["widgets_values"][:3] == [1280, 720, 121]
    assert active["102"]["widgets_values"][2] == "h264"

def test_official_hunyuan_t2v_source_has_expected_active_nodes():
    engine_root = Path(__file__).resolve().parents[1]
    source_path = engine_root / "config" / "hunyuanvideo15_t2v_720p.source.json"
    workflow = json.loads(source_path.read_text(encoding="utf-8"))
    active = {str(node["id"]): node for node in workflow["nodes"] if node.get("mode", 0) == 0}

    assert active["44"]["type"] == "CLIPTextEncode"
    assert active["93"]["type"] == "CLIPTextEncode"
    assert active["124"]["type"] == "EmptyHunyuanVideo15Latent"
    assert active["102"]["type"] == "SaveVideo"
    assert active["124"]["widgets_values"][:3] == [1280, 720, 121]
    assert active["102"]["widgets_values"][2] == "h264"

def test_mp4_header_validation():
    from app import _is_mp4_header
    assert _is_mp4_header(b"\\x00\\x00\\x00\\x18ftypisom" + b"0" * 56)
    assert not _is_mp4_header(b"not an mp4 file")
    assert not _is_mp4_header(b"ftyp")

def test_mode_specific_config_overrides_shared_default(monkeypatch):
    monkeypatch.setenv("PROMPT_NODE_INPUT", "1.text")
    monkeypatch.setenv("PROMPT_NODE_INPUT_T2V", "44.text")
    monkeypatch.setenv("PROMPT_NODE_INPUT_I2V", "80.text")
    assert _mode_config("PROMPT_NODE_INPUT", "text_to_video") == "44.text"
    assert _mode_config("PROMPT_NODE_INPUT", "image_to_video") == "80.text"


def test_mode_config_falls_back_to_shared_default(monkeypatch):
    monkeypatch.setenv("PROMPT_NODE_INPUT", "1.text")
    monkeypatch.delenv("PROMPT_NODE_INPUT_T2V", raising=False)
    assert _mode_config("PROMPT_NODE_INPUT", "text_to_video") == "1.text"


def test_generate_video_rejects_unknown_mode():
    with pytest.raises(ValueError, match="Modo de geração"):
        generate_video("test", mode="unsupported")


def test_generate_video_requires_image_for_i2v():
    with pytest.raises(ValueError, match="exige uma imagem"):
        generate_video("test", mode="image_to_video")


def test_generate_video_rejects_image_for_t2v():
    with pytest.raises(ValueError, match="não aceita imagem"):
        generate_video("test", reference_path="sample.png", mode="text_to_video")

@pytest.mark.parametrize("mode,has_image,expected", [
    ("auto", False, "text_to_video"),
    ("auto", True, "image_to_video"),
    ("text_to_video", False, "text_to_video"),
    ("image_to_video", True, "image_to_video"),
])
def test_resolve_generation_mode(mode, has_image, expected):
    from app import _resolve_generation_mode
    assert _resolve_generation_mode(mode, has_image) == expected


@pytest.mark.parametrize("mode,has_image", [
    ("invalid", False),
    ("image_to_video", False),
    ("text_to_video", True),
])
def test_resolve_generation_mode_rejects_mismatch(mode, has_image):
    from app import _resolve_generation_mode
    with pytest.raises(HTTPException):
        _resolve_generation_mode(mode, has_image)

def test_expired_lease_is_requeued_until_attempt_limit():
    from app import _recover_expired_job
    data = {"status": "running", "attempts": 0, "worker_id": "w1", "lease_until": 1}
    assert _recover_expired_job(data, max_attempts=3) == "queued"
    assert data["attempts"] == 1
    assert data["worker_id"] is None
    assert data["error"] is None


def test_expired_lease_stops_after_max_attempts():
    from app import _recover_expired_job
    data = {"status": "running", "attempts": 2, "worker_id": "w1", "lease_until": 1}
    assert _recover_expired_job(data, max_attempts=3) == "failed"
    assert data["status"] == "failed"
    assert data["attempts"] == 3
    assert data["worker_id"] is None
    assert "limite" in data["error"]

def test_explicit_worker_failure_is_requeued_until_attempt_limit():
    from app import _record_worker_failure
    data = {"status": "running", "attempts": 0, "worker_id": "w1", "lease_until": 99}
    assert _record_worker_failure(data, "GPU temporarily unavailable", max_attempts=3) == "queued"
    assert data["status"] == "queued"
    assert data["attempts"] == 1
    assert data["worker_id"] is None
    assert data["lease_until"] is None
    assert data["error"] is None
    assert data["last_error"] == "GPU temporarily unavailable"
    assert data["completed_at"] is None


def test_explicit_worker_failure_stops_at_attempt_limit():
    from app import _record_worker_failure
    data = {"status": "running", "attempts": 2, "worker_id": "w1", "lease_until": 99}
    assert _record_worker_failure(data, "model missing", max_attempts=3) == "failed"
    assert data["status"] == "failed"
    assert data["attempts"] == 3
    assert data["worker_id"] is None
    assert data["error"] == "model missing"
    assert data["last_error"] == "model missing"
    assert data["completed_at"] is not None

