import os
import uuid
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.responses import FileResponse
from redis import Redis
from rq import Queue
from rq.job import Job

DATA_DIR = Path(os.getenv("DATA_DIR", "/data"))
REF_DIR = DATA_DIR / "references"
RESULT_DIR = DATA_DIR / "results"
for directory in (REF_DIR, RESULT_DIR):
    directory.mkdir(parents=True, exist_ok=True)

redis_conn = Redis.from_url(os.getenv("REDIS_URL", "redis://redis:6379/0"))
queue = Queue("video", connection=redis_conn, default_timeout=60 * 60)
app = FastAPI(title="Estúdio 3D Infantil GPU Engine", version="0.1.0")

def authorize(authorization: Optional[str]):
    expected = os.getenv("API_TOKEN", "")
    if not expected or authorization != f"Bearer {expected}":
        raise HTTPException(status_code=401, detail="Autorização inválida.")

@app.get("/health")
def health():
    try:
        redis_conn.ping()
        return {"ok": True, "queue": queue.name, "gpu_worker": "separado"}
    except Exception:
        raise HTTPException(status_code=503, detail="Fila indisponível.")

@app.post("/jobs", status_code=202)
async def create_job(
    prompt: str = Form(...),
    negative_prompt: str = Form(""),
    duration_seconds: int = Form(8),
    reference_image: Optional[UploadFile] = File(None),
    authorization: Optional[str] = Header(None),
):
    authorize(authorization)
    prompt = prompt.strip()
    if not prompt or len(prompt) > 12000:
        raise HTTPException(status_code=400, detail="A descrição deve ter entre 1 e 12000 caracteres.")
    if not 2 <= duration_seconds <= 30:
        raise HTTPException(status_code=400, detail="Duração permitida nesta versão: 2 a 30 segundos.")

    reference_path = None
    if reference_image and reference_image.filename:
        allowed = {"image/png", "image/jpeg", "image/webp"}
        if reference_image.content_type not in allowed:
            raise HTTPException(status_code=415, detail="Envie uma imagem PNG, JPEG ou WebP. Referência em vídeo ainda não está habilitada.")
        payload = await reference_image.read()
        max_bytes = int(os.getenv("MAX_UPLOAD_MB", "20")) * 1024 * 1024
        if len(payload) > max_bytes:
            raise HTTPException(status_code=413, detail="Imagem de referência excede o limite de upload.")
        suffix = {"image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp"}[reference_image.content_type]
        reference_path = str(REF_DIR / f"{uuid.uuid4().hex}{suffix}")
        Path(reference_path).write_bytes(payload)

    job = queue.enqueue(
        "worker.generate_video",
        prompt,
        negative_prompt[:4000],
        reference_path,
        duration_seconds,
        job_timeout=60 * 60,
        result_ttl=60 * 60 * 24,
        failure_ttl=60 * 60 * 24,
    )
    return {"job_id": job.id, "status": "queued"}

@app.get("/jobs/{job_id}")
def get_job(job_id: str, authorization: Optional[str] = Header(None)):
    authorize(authorization)
    try:
        job = Job.fetch(job_id, connection=redis_conn)
    except Exception:
        raise HTTPException(status_code=404, detail="Trabalho não encontrado.")
    status = job.get_status(refresh=True)
    payload = {"job_id": job.id, "status": status}
    if status == "finished" and isinstance(job.result, dict):
        payload["result_ready"] = bool(job.result.get("result_path"))
    if status == "failed":
        payload["error"] = str(job.exc_info or "Falha no processamento")[-3000:]
    return payload

@app.get("/jobs/{job_id}/result")
def get_result(job_id: str, authorization: Optional[str] = Header(None)):
    authorize(authorization)
    try:
        job = Job.fetch(job_id, connection=redis_conn)
    except Exception:
        raise HTTPException(status_code=404, detail="Trabalho não encontrado.")
    if job.get_status(refresh=True) != "finished" or not isinstance(job.result, dict):
        raise HTTPException(status_code=409, detail="O vídeo ainda não está pronto.")
    result_path = Path(job.result.get("result_path", ""))
    if not result_path.is_file() or result_path.suffix.lower() != ".mp4":
        raise HTTPException(status_code=404, detail="Vídeo final não encontrado.")
    return FileResponse(result_path, media_type="video/mp4", filename=f"estudio-{job_id}.mp4")
