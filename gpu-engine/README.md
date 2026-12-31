# Estúdio 3D Infantil — GPU coordinator (foundation)

This isolated service does not change the GitHub Pages interface. It is a coordinator plus a pull-based GPU worker protocol; it is not yet a deployed or verified video generator.

## Safer worker-pull protocol

- The API stores jobs in Redis and never exposes Redis or ComfyUI to the internet.
- An administrator creates a distinct worker credential at `POST /admin/workers`; the token is shown once and can be revoked.
- A volunteer worker initiates outbound HTTPS polling to `GET /worker/claim`. No inbound router port is required.
- A worker can download only the reference image attached to its currently leased job and can upload only that job's MP4.
- The GPU worker runs ComfyUI locally and uses the configured API-format workflow.
- Expired leases and explicit worker failures are retried up to `MAX_JOB_ATTEMPTS` (default 3 total attempts); after the limit the job is marked failed instead of looping forever. A failed attempt is recorded in `last_error`; the public `error` field is populated only after the final failure. Current lease length defaults to one hour.

## API

Admin/user endpoints require `Authorization: Bearer API_TOKEN`:
- `GET /health`
- `POST /admin/workers` (multipart `name`; returns worker token once)
- `POST /admin/workers/{worker_id}/revoke`
- `POST /jobs` (multipart prompt, optional negative_prompt, duration_seconds 2–30, generation_mode=`auto|text_to_video|image_to_video`, optional PNG/JPEG/WebP reference_image)
- `GET /jobs/{job_id}`
- `GET /jobs/{job_id}/result`

Worker endpoints require its own `Authorization: Bearer WORKER_TOKEN`:
- `GET /worker/claim`
- `POST /worker/jobs/{job_id}/heartbeat` (renova o prazo enquanto a GPU processa)
- `GET /worker/jobs/{job_id}/reference`
- `POST /worker/jobs/{job_id}/complete` (multipart MP4)
- `POST /worker/jobs/{job_id}/fail` (multipart error)

## Run coordinator

1. Copy `.env.example` to `.env`, set a long random `API_TOKEN`.
2. Put the coordinator behind HTTPS. Do not expose Redis.
3. Run `docker compose up --build -d`.

## Run a volunteer GPU worker

On a trusted GPU computer (Python 3.11+), install `requests` and the ComfyUI environment/model. Keep `worker.py` and `gpu_worker.py` together, and place two tested ComfyUI API-format workflows at `config/t2v-api.json` and `config/i2v-api.json` (or set `WORKFLOW_PATH_T2V` and `WORKFLOW_PATH_I2V`). The default ComfyUI address is `http://127.0.0.1:8188`. Configure the mode-specific node mappings (`PROMPT_NODE_INPUT_T2V`, `PROMPT_NODE_INPUT_I2V`, and the matching duration/negative/image settings) to match each exact API export. Set `COORDINATOR_URL` to the HTTPS coordinator URL and `WORKER_TOKEN` to the token issued to that worker, then run `python gpu_worker.py`. The agent checks TLS by default, polls for jobs, downloads the optional reference image, renews its lease while rendering, and uploads the MP4.

The worker initiates outbound connections only. Contributors must be told that prompts and reference images are sent to their machine for rendering. Never give a volunteer the admin API token.

## Important limitations

- This is a protocol foundation, not a public production service. It has not been deployed or tested end-to-end against a real GPU.
- There is no GPU currently connected and no exported API-format workflow or model file has been executed on hardware; video-reference conditioning is not implemented, no public user authentication, no rate limiting, no moderation, and no production object storage/retention policy.
- O worker renova a lease durante a geração; se perder a conexão por tempo suficiente, o trabalho pode expirar e voltar à fila. Falhas explícitas também voltam à fila até `MAX_JOB_ATTEMPTS`; depois disso o trabalho termina como `failed`. O protocolo ainda não implementa backoff entre tentativas.
- HTTPS, strict firewalling, monitoring, upload quotas and operational review are required before public use.
- Do not connect the front-end creation button until the service is deployed and a real generation test succeeds.
