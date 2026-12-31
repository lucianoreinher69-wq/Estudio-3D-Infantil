import pytest

from worker import _find_video, _set_node_input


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
