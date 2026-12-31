import copy
import json
import os
import time
import uuid
from pathlib import Path
from urllib.parse import urlencode

import requests

DATA_DIR = Path(os.getenv("DATA_DIR", "./data"))
RESULT_DIR = DATA_DIR / "results"
RESULT_DIR.mkdir(parents=True, exist_ok=True)
COMFYUI_URL = os.getenv("COMFYUI_URL", "http://127.0.0.1:8188").rstrip("/")
WORKFLOW_PATH = Path(os.getenv("WORKFLOW_PATH", "./config/workflow.json"))

def _set_node_input(workflow, setting, value):
    if not setting:
        return
    if "." not in setting:
        raise ValueError(f"Configuração de nó inválida: {setting}")
    node_id, input_name = setting.split(".", 1)
    node = workflow.get(node_id)
    if not isinstance(node, dict) or not isinstance(node.get("inputs"), dict):
        raise ValueError(f"Nó {node_id} não existe no workflow ComfyUI.")
    if input_name not in node["inputs"]:
        raise ValueError(f"Entrada {input_name} não existe no nó {node_id}.")
    node["inputs"][input_name] = value

def _duration_frames(duration_seconds, fps=24, offset=1):
    if duration_seconds <= 0 or fps <= 0 or offset < 0:
        raise ValueError("Duração, FPS ou deslocamento de frames inválido.")
    return int(round(float(duration_seconds) * float(fps))) + int(offset)


def _upload_reference(path):
    with open(path, "rb") as image:
        response = requests.post(
            f"{COMFYUI_URL}/upload/image",
            files={"image": (Path(path).name, image, "application/octet-stream")},
            data={"overwrite": "true"},
            timeout=120,
        )
    response.raise_for_status()
    data = response.json()
    return data["name"]

def _find_video(history_item):
    outputs = history_item.get("outputs", {})
    for node_output in outputs.values():
        for key in ("videos", "gifs"):
            for item in node_output.get(key, []) or []:
                filename = item.get("filename")
                if filename and Path(filename).suffix.lower() in {".mp4"}:
                    return item
    return None

def generate_video(prompt, negative_prompt="", reference_path=None, duration_seconds=8):
    if not WORKFLOW_PATH.is_file():
        raise RuntimeError("workflow.json ausente: configure e teste um workflow real de vídeo no ComfyUI.")
    workflow = json.loads(WORKFLOW_PATH.read_text(encoding="utf-8"))
    workflow = copy.deepcopy(workflow)
    _set_node_input(workflow, os.getenv("PROMPT_NODE_INPUT", ""), prompt)
    if negative_prompt:
        _set_node_input(workflow, os.getenv("NEGATIVE_NODE_INPUT", ""), negative_prompt)
    if reference_path:
        image_name = _upload_reference(reference_path)
        _set_node_input(workflow, os.getenv("IMAGE_NODE_INPUT", ""), image_name)
    frames_setting = os.getenv("DURATION_FRAMES_NODE_INPUT", "")
    if frames_setting:
        fps = float(os.getenv("VIDEO_FPS", "24"))
        offset = int(os.getenv("VIDEO_FRAME_OFFSET", "1"))
        _set_node_input(workflow, frames_setting, _duration_frames(duration_seconds, fps, offset))
    else:
        _set_node_input(workflow, os.getenv("DURATION_SECONDS_NODE_INPUT", ""), int(duration_seconds))

    submitted = requests.post(f"{COMFYUI_URL}/prompt", json={"prompt": workflow}, timeout=60)
    submitted.raise_for_status()
    prompt_id = submitted.json().get("prompt_id")
    if not prompt_id:
        raise RuntimeError(f"ComfyUI não retornou prompt_id: {submitted.text[:1000]}")

    deadline = time.time() + 55 * 60
    while time.time() < deadline:
        time.sleep(4)
        response = requests.get(f"{COMFYUI_URL}/history/{prompt_id}", timeout=60)
        response.raise_for_status()
        history = response.json().get(prompt_id)
        if not history:
            continue
        video = _find_video(history)
        if video:
            params = urlencode({
                "filename": video["filename"],
                "subfolder": video.get("subfolder", ""),
                "type": video.get("type", "output"),
            })
            content = requests.get(f"{COMFYUI_URL}/view?{params}", timeout=300)
            content.raise_for_status()
            if len(content.content) < 1024:
                raise RuntimeError("O arquivo de vídeo retornado parece inválido.")
            destination = RESULT_DIR / f"{uuid.uuid4().hex}{Path(video['filename']).suffix.lower()}"
            destination.write_bytes(content.content)
            return {"result_path": str(destination), "prompt_id": prompt_id}
        if history.get("status", {}).get("status_str") == "error":
            raise RuntimeError("ComfyUI falhou ao executar o workflow.")
    raise TimeoutError("A geração excedeu o tempo máximo de processamento.")
