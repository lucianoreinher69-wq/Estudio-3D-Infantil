"""Outbound-only GPU volunteer agent. Runs one ComfyUI workflow at a time."""
import logging
import os
import tempfile
import threading
import time
from pathlib import Path
from urllib.parse import urlparse

import requests
from worker import generate_video

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
log = logging.getLogger("studio-gpu-worker")
COORDINATOR_URL = os.getenv("COORDINATOR_URL", "").rstrip("/")
WORKER_TOKEN = os.getenv("WORKER_TOKEN", "")
POLL_SECONDS = max(2, int(os.getenv("POLL_SECONDS", "5")))
HEARTBEAT_SECONDS = max(15, int(os.getenv("HEARTBEAT_SECONDS", "60")))
VERIFY_TLS = os.getenv("VERIFY_TLS", "true").lower() not in {"0", "false", "no"}
TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "60"))

def validate_config():
    if not COORDINATOR_URL or not WORKER_TOKEN:
        raise RuntimeError("Configure COORDINATOR_URL e WORKER_TOKEN.")
    parsed = urlparse(COORDINATOR_URL)
    local = parsed.hostname in {"localhost", "127.0.0.1", "::1"}
    if parsed.scheme != "https" and not (parsed.scheme == "http" and local):
        raise RuntimeError("O coordenador deve usar HTTPS (HTTP só é permitido em localhost).")
    if not VERIFY_TLS and not local:
        raise RuntimeError("Não desative a validação TLS fora de localhost.")

class Coordinator:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({"Authorization": f"Bearer {WORKER_TOKEN}"})
    def claim(self):
        r = self.session.get(f"{COORDINATOR_URL}/worker/claim", timeout=TIMEOUT, verify=VERIFY_TLS)
        r.raise_for_status()
        return r.json().get("job")
    def download_reference(self, job_id, path):
        r = self.session.get(f"{COORDINATOR_URL}/worker/jobs/{job_id}/reference", timeout=TIMEOUT, verify=VERIFY_TLS)
        r.raise_for_status()
        content_type = r.headers.get("content-type", "").split(";", 1)[0].lower()
        suffix = { "image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp" }.get(content_type)
        if not suffix:
            raise RuntimeError("O coordenador devolveu uma referência com tipo de imagem não suportado.")
        target = Path(path).with_suffix(suffix)
        target.write_bytes(r.content)
        return str(target)
    def heartbeat_loop(self, job_id, stop):
        # Keep heartbeat traffic isolated from the main upload/download session.
        with requests.Session() as heartbeat_session:
            heartbeat_session.headers.update({"Authorization": f"Bearer {WORKER_TOKEN}"})
            while not stop.wait(HEARTBEAT_SECONDS):
                try:
                    r = heartbeat_session.post(
                        f"{COORDINATOR_URL}/worker/jobs/{job_id}/heartbeat",
                        timeout=TIMEOUT, verify=VERIFY_TLS,
                    )
                    r.raise_for_status()
                except requests.RequestException:
                    log.exception("Falha ao renovar lease de %s", job_id)
    def complete(self, job_id, path):
        with open(path, "rb") as f:
            r = self.session.post(f"{COORDINATOR_URL}/worker/jobs/{job_id}/complete",
                files={"result": (Path(path).name, f, "video/mp4")},
                timeout=(TIMEOUT, 900), verify=VERIFY_TLS)
        r.raise_for_status()
    def fail(self, job_id, message):
        r = self.session.post(f"{COORDINATOR_URL}/worker/jobs/{job_id}/fail",
            data={"error": message[:1000]}, timeout=TIMEOUT, verify=VERIFY_TLS)
        r.raise_for_status()

def process_job(api, job):
    job_id = job["job_id"]
    stop = threading.Event()
    heartbeat = threading.Thread(target=api.heartbeat_loop, args=(job_id, stop), daemon=True)
    heartbeat.start()
    try:
        with tempfile.TemporaryDirectory(prefix="studio-job-") as tmp:
            reference = None
            if job.get("has_reference_image"):
                reference = api.download_reference(job_id, str(Path(tmp) / "reference-image"))
            generated = generate_video(prompt=job["prompt"],
                negative_prompt=job.get("negative_prompt", ""),
                reference_path=reference,
                duration_seconds=int(job.get("duration_seconds", 8)),
                mode=job.get("generation_mode", "text_to_video"))
            video = Path(generated["result_path"])
            if video.suffix.lower() != ".mp4" or not video.is_file():
                raise RuntimeError("O workflow não produziu um arquivo MP4.")
            api.complete(job_id, video)
            log.info("Trabalho %s concluído.", job_id)
    except Exception as exc:
        log.exception("Falha no trabalho %s", job_id)
        try:
            api.fail(job_id, str(exc))
        except requests.RequestException:
            log.exception("Não foi possível informar a falha ao coordenador.")
    finally:
        stop.set()
        heartbeat.join(timeout=2)

def main():
    validate_config()
    api = Coordinator()
    log.info("Worker iniciado em modo de conexão de saída: %s", COORDINATOR_URL)
    while True:
        try:
            job = api.claim()
            if job:
                process_job(api, job)
            else:
                time.sleep(POLL_SECONDS)
        except KeyboardInterrupt:
            log.info("Worker encerrado.")
            break
        except requests.RequestException:
            log.exception("Falha de comunicação; nova tentativa em %s s.", POLL_SECONDS)
            time.sleep(POLL_SECONDS)

if __name__ == "__main__":
    main()
