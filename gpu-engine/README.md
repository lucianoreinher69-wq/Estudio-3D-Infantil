# Estúdio 3D Infantil — GPU Engine (foundation)

This folder is an isolated backend foundation. It does **not** change the GitHub Pages interface and it does not pretend that a GPU exists inside the website.

## Architecture

- `api`: authenticated HTTP API for submitting a prompt and optional reference image.
- `redis`: job queue.
- `worker`: sends a ComfyUI workflow to a GPU host, waits for completion, and stores the rendered video.
- `ComfyUI`: runs separately on a machine with a supported NVIDIA GPU and the selected open video model installed.

The browser must call the API through a protected server-side integration; never expose ComfyUI or the secret API token in public JavaScript.

## Current status

This is the first backend foundation, **not a deployed video generator**. A GPU host, model weights, and a ComfyUI API workflow exported from a tested text-to-video or image-to-video graph are still required. No provider credits are used by this code, but GPU hardware and hosting still have real operating costs.

The first adapter accepts text and an optional still-image reference. Video-reference conditioning needs a model/workflow that explicitly supports video input and is not claimed as implemented here.

## Configure

1. Copy `.env.example` to `.env` and set a long random `API_TOKEN`.
2. Set `COMFYUI_URL` to the private address of the GPU machine's ComfyUI API.
3. Export a working ComfyUI API-format workflow to `config/workflow.json`.
4. Set the node mappings in `.env` as `node_id.input_name`. See [config/README.md](config/README.md).
5. Confirm that the workflow saves an MP4/WebM/MOV output.
6. Start with `docker compose up --build -d`.

The workflow must be tested on the GPU host. This project does not download multi-gigabyte model weights automatically.

## API

All endpoints require `Authorization: Bearer <API_TOKEN>`.

- `GET /health` — API/queue health.
- `POST /jobs` — multipart form with `prompt` (required), optional `negative_prompt`, optional `reference_image` (PNG/JPEG/WebP), and optional `duration_seconds` (2–30).
- `GET /jobs/{job_id}` — queued/running/finished/failed status.
- `GET /jobs/{job_id}/result` — downloads the completed video.

A completed job only appears after ComfyUI has returned a video file. Errors remain visible in job status; the API never substitutes a canned animation.

## Security and next steps

Do not expose this API publicly until HTTPS, user authentication, rate limiting, abuse controls, upload limits, and storage cleanup are configured. The included bearer token is a development gate, not a complete public-service security system. Next engineering step: validate a real Wan/LTX ComfyUI workflow on an actual GPU host, add video-reference support, and connect the existing creation button without changing its layout.
