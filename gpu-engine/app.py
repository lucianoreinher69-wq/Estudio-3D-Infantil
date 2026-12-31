import hashlib
import json
import os
import secrets
import time
import uuid
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.responses import FileResponse
from redis import Redis

DATA_DIR = Path(os.getenv("DATA_DIR", "/data"))
REF_DIR = DATA_DIR / "references"
RESULT_DIR = DATA_DIR / "results"
for directory in (REF_DIR, RESULT_DIR):
    directory.mkdir(parents=True, exist_ok=True)

redis_conn = Redis.from_url(os.getenv("REDIS_URL", "redis://redis:6379/0"), decode_responses=True)
app = FastAPI(title="Estúdio 3D Infantil GPU Coordinator", version="0.2.0")
QUEUE_KEY = "studio:jobs:queued"
LEASE_KEY = "studio:jobs:leases"
WORKER_PREFIX = "studio:workers:"
JOB_PREFIX = "studio:jobs:"
LEASE_SECONDS = int(os.getenv("WORKER_LEASE_SECONDS", "3600"))
MAX_JOB_ATTEMPTS = max(1, int(os.getenv("MAX_JOB_ATTEMPTS", "3")))
MAX_RESULT_MB = int(os.getenv("MAX_RESULT_MB", "500"))

def _digest(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()

def _resolve_generation_mode(mode: str, has_reference: bool) -> str:
    if mode not in {"auto", "text_to_video", "image_to_video"}:
        raise HTTPException(status_code=400, detail="Modo inválido: use auto, text_to_video ou image_to_video.")
    if mode == "auto":
        mode = "image_to_video" if has_reference else "text_to_video"
    if mode == "image_to_video" and not has_reference:
        raise HTTPException(status_code=400, detail="O modo imagem para vídeo exige uma imagem de referência.")
    if mode == "text_to_video" and has_reference:
        raise HTTPException(status_code=400, detail="Remova a imagem de referência ou escolha o modo imagem para vídeo.")
    return mode


def _admin(authorization: Optional[str]):
    expected = os.getenv("API_TOKEN", "")
    if not expected or authorization != f"Bearer {expected}":
        raise HTTPException(status_code=401, detail="Autorização administrativa inválida.")

def _worker(authorization: Optional[str]):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Token de worker ausente.")
    token = authorization[7:]
    worker_id = redis_conn.get("studio:worker-token:" + _digest(token))
    if not worker_id:
        raise HTTPException(status_code=401, detail="Token de worker inválido ou revogado.")
    return worker_id

def _job(job_id: str):
    raw = redis_conn.get(JOB_PREFIX + job_id)
    if not raw:
        raise HTTPException(status_code=404, detail="Trabalho não encontrado.")
    return json.loads(raw)

def _assert_active_lease(data, worker_id: str):
    if (data.get("status") != "running"
            or data.get("worker_id") != worker_id
            or int(data.get("lease_until") or 0) <= int(time.time())):
        raise HTTPException(status_code=403, detail="Lease expirado ou inválido para este worker.")

def _save_job(data):
    redis_conn.set(JOB_PREFIX + data["job_id"], json.dumps(data))


def _is_mp4_header(header: bytes) -> bool:
    return len(header) >= 8 and b"ftyp" in header[:64]

def _recover_expired_job(data, max_attempts=MAX_JOB_ATTEMPTS):
    attempts = int(data.get("attempts", 0)) + 1
    if attempts >= max_attempts:
        data.update(status="failed", attempts=attempts, worker_id=None, lease_until=None,
                    error="A reserva expirou após o limite de tentativas.", completed_at=int(time.time()))
        return "failed"
    data.update(status="queued", attempts=attempts, worker_id=None, lease_until=None, error=None)
    return "queued"

def _record_worker_failure(data, error, max_attempts=MAX_JOB_ATTEMPTS):
    attempts = int(data.get("attempts", 0)) + 1
    message = (error or "Falha no worker")[:1000]
    data.update(attempts=attempts, last_error=message, worker_id=None, lease_until=None,
                result_path=None)
    if attempts >= max_attempts:
        data.update(status="failed", error=message, completed_at=int(time.time()))
        return "failed"
    data.update(status="queued", error=None, completed_at=None)
    return "queued"


def _recover_expired_leases():
    expired = redis_conn.zrangebyscore(LEASE_KEY, "-inf", time.time())
    for job_id in expired:
        raw = redis_conn.get(JOB_PREFIX + job_id)
        if raw:
            data = json.loads(raw)
            if data.get("status") == "running":
                recovered_status = _recover_expired_job(data)
                _save_job(data)
                redis_conn.lrem(QUEUE_KEY, 0, job_id)
                if recovered_status == "queued":
                    redis_conn.rpush(QUEUE_KEY, job_id)
        redis_conn.zrem(LEASE_KEY, job_id)

@app.get("/health")
def health():
    try:
        redis_conn.ping()
        return {"ok": True, "queue_depth": redis_conn.llen(QUEUE_KEY), "protocol": "worker-pull-v1"}
    except Exception:
        raise HTTPException(status_code=503, detail="Coordenador indisponível.")

@app.post("/admin/workers", status_code=201)
def register_worker(name: str = Form(...), authorization: Optional[str] = Header(None)):
    _admin(authorization)
    name = name.strip()[:80]
    if not name:
        raise HTTPException(status_code=400, detail="Informe um nome para o worker.")
    worker_id = uuid.uuid4().hex
    token = secrets.token_urlsafe(36)
    redis_conn.hset(WORKER_PREFIX + worker_id, mapping={"name": name, "active": "1", "created_at": str(int(time.time()))})
    redis_conn.set("studio:worker-token:" + _digest(token), worker_id)
    return {"worker_id": worker_id, "worker_token": token, "warning": "Guarde este token agora; ele não será exibido novamente."}

@app.post("/admin/workers/{worker_id}/revoke")
def revoke_worker(worker_id: str, authorization: Optional[str] = Header(None)):
    _admin(authorization)
    if not redis_conn.exists(WORKER_PREFIX + worker_id):
        raise HTTPException(status_code=404, detail="Worker não encontrado.")
    redis_conn.hset(WORKER_PREFIX + worker_id, "active", "0")
    for key in redis_conn.scan_iter("studio:worker-token:*"):
        if redis_conn.get(key) == worker_id:
            redis_conn.delete(key)
    return {"worker_id": worker_id, "revoked": True}

@app.post("/jobs", status_code=202)
async def create_job(
    prompt: str = Form(...),
    negative_prompt: str = Form(""),
    duration_seconds: int = Form(8),
    generation_mode: str = Form("auto"),
    reference_image: Optional[UploadFile] = File(None),
    authorization: Optional[str] = Header(None),
):
    _admin(authorization)
    prompt = prompt.strip()
    if not prompt or len(prompt) > 12000:
        raise HTTPException(status_code=400, detail="A descrição deve ter entre 1 e 12000 caracteres.")
    if not 2 <= duration_seconds <= 30:
        raise HTTPException(status_code=400, detail="Duração permitida: 2 a 30 segundos.")
    reference_path = None
    if reference_image and reference_image.filename:
        allowed = {"image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp"}
        if reference_image.content_type not in allowed:
            raise HTTPException(status_code=415, detail="Referência aceita nesta versão: PNG, JPEG ou WebP. Vídeo ainda não está habilitado.")
        payload = await reference_image.read()
        if not payload or len(payload) > int(os.getenv("MAX_UPLOAD_MB", "20")) * 1024 * 1024:
            raise HTTPException(status_code=413, detail="Imagem vazia ou acima do limite de upload.")
        reference_path = str(REF_DIR / f"{uuid.uuid4().hex}{allowed[reference_image.content_type]}")
        Path(reference_path).write_bytes(payload)
    generation_mode = _resolve_generation_mode(generation_mode, bool(reference_path))
    job_id = uuid.uuid4().hex
    data = {"job_id": job_id, "status": "queued", "prompt": prompt, "negative_prompt": negative_prompt[:4000],
            "duration_seconds": duration_seconds, "generation_mode": generation_mode, "attempts": 0,
            "reference_path": reference_path, "created_at": int(time.time()),
            "worker_id": None, "lease_until": None, "result_path": None, "error": None}
    _save_job(data)
    redis_conn.rpush(QUEUE_KEY, job_id)
    return {"job_id": job_id, "status": "queued"}

@app.get("/worker/claim")
def claim_job(authorization: Optional[str] = Header(None)):
    worker_id = _worker(authorization)
    if redis_conn.hget(WORKER_PREFIX + worker_id, "active") != "1":
        raise HTTPException(status_code=403, detail="Worker revogado.")
    _recover_expired_leases()
    while True:
        job_id = redis_conn.lpop(QUEUE_KEY)
        if not job_id:
            return {"job": None}
        raw = redis_conn.get(JOB_PREFIX + job_id)
        if not raw:
            continue
        data = json.loads(raw)
        if data.get("status") != "queued":
            continue
        lease_until = int(time.time()) + LEASE_SECONDS
        data.update(status="running", worker_id=worker_id, lease_until=lease_until)
        _save_job(data)
        redis_conn.zadd(LEASE_KEY, {job_id: lease_until})
        return {"job": {"job_id": job_id, "prompt": data["prompt"], "negative_prompt": data["negative_prompt"],
                        "duration_seconds": data["duration_seconds"], "generation_mode": data["generation_mode"],
                        "has_reference_image": bool(data["reference_path"]), "lease_seconds": LEASE_SECONDS}}

@app.post("/worker/jobs/{job_id}/heartbeat")
def heartbeat_job(job_id: str, authorization: Optional[str] = Header(None)):
    worker_id = _worker(authorization)
    data = _job(job_id)
    _assert_active_lease(data, worker_id)
    lease_until = int(time.time()) + LEASE_SECONDS
    data["lease_until"] = lease_until
    _save_job(data)
    redis_conn.zadd(LEASE_KEY, {job_id: lease_until})
    return {"job_id": job_id, "lease_until": lease_until}


@app.get("/worker/jobs/{job_id}/reference")
def get_reference(job_id: str, authorization: Optional[str] = Header(None)):
    worker_id = _worker(authorization)
    data = _job(job_id)
    _assert_active_lease(data, worker_id)
    path = data.get("reference_path")
    if not path or not Path(path).is_file():
        raise HTTPException(status_code=404, detail="Imagem de referência não encontrada.")
    return FileResponse(path)

@app.post("/worker/jobs/{job_id}/complete")
async def complete_job(job_id: str, result: UploadFile = File(...), authorization: Optional[str] = Header(None)):
    worker_id = _worker(authorization)
    data = _job(job_id)
    _assert_active_lease(data, worker_id)
    if result.content_type not in {"video/mp4", "application/octet-stream"}:
        raise HTTPException(status_code=415, detail="O resultado deve ser MP4.")
    max_bytes = MAX_RESULT_MB * 1024 * 1024
    if result.size is not None and result.size > max_bytes:
        raise HTTPException(status_code=413, detail="Vídeo acima do limite permitido.")
    destination = RESULT_DIR / f"{job_id}.mp4"
    temporary = RESULT_DIR / f".{job_id}.upload"
    total = 0
    header = b""
    try:
        with temporary.open("wb") as output:
            while chunk := await result.read(1024 * 1024):
                total += len(chunk)
                if total > max_bytes:
                    raise HTTPException(status_code=413, detail="Vídeo acima do limite permitido.")
                if len(header) < 64:
                    header += chunk[:64 - len(header)]
                output.write(chunk)
        if total < 1024 or not _is_mp4_header(header):
            raise HTTPException(status_code=422, detail="Arquivo MP4 inválido ou fora do limite.")
        os.replace(temporary, destination)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
    data.update(status="finished", result_path=str(destination), completed_at=int(time.time()), lease_until=None)
    _save_job(data)
    redis_conn.zrem(LEASE_KEY, job_id)
    return {"job_id": job_id, "status": "finished"}

@app.post("/worker/jobs/{job_id}/fail")
def fail_job(job_id: str, error: str = Form("Falha no worker"), authorization: Optional[str] = Header(None)):
    worker_id = _worker(authorization)
    data = _job(job_id)
    _assert_active_lease(data, worker_id)
    status = _record_worker_failure(data, error)
    _save_job(data)
    redis_conn.zrem(LEASE_KEY, job_id)
    if status == "queued":
        redis_conn.lrem(QUEUE_KEY, 0, job_id)
        redis_conn.rpush(QUEUE_KEY, job_id)
    return {"job_id": job_id, "status": status, "attempts": data["attempts"]}

@app.get("/jobs/{job_id}")
def get_job(job_id: str, authorization: Optional[str] = Header(None)):
    _admin(authorization)
    data = _job(job_id)
    return {key: data.get(key) for key in ("job_id", "status", "created_at", "completed_at", "error", "worker_id")}

@app.get("/jobs/{job_id}/result")
def get_result(job_id: str, authorization: Optional[str] = Header(None)):
    _admin(authorization)
    data = _job(job_id)
    path = Path(data.get("result_path") or "")
    if data.get("status") != "finished" or not path.is_file():
        raise HTTPException(status_code=409, detail="O vídeo ainda não está pronto.")
    return FileResponse(path, media_type="video/mp4", filename=f"estudio-{job_id}.mp4")
