# Estúdio 3D Infantil — GPU Engine (foundation)

This folder is an isolated backend foundation. It does **not** change the GitHub Pages interface and it does not pretend that a GPU exists inside the website.

## Architecture

- `api`: authenticated HTTP API for submitting a prompt and optional reference image.
- `redis`: durable job queue.
- `worker`: sends a ComfyUI workflow to a GPU host, waits for completion, and stores the rendered video.
- `ComfyUI`: runs separately on a machine with a supported NVIDIA GPU and the chosen open video model installed.

The browser must call the API, never ComfyUI directly. Keep `API_TOKEN` and GPU-host credentials on the server.

## Current status

This is the first backend foundation, **not a deployed video generator**. A GPU host, model weights, and a ComfyUI API workflow exported from the selected image-to-video/text-to-video graph are still required. No provider credits are used by this code, but GPU hardware and hosting still have real operating costs.

The first adapter accepts text and an optional still-image reference. Video-reference conditioning needs a model/workflow that explicitly supports video input and is not claimed as implemented here.

## Configure

1. Copy `.env.example` to `.env` and set a long random `API_TOKEN`.
2. Set `COMFYUI_URL` to the private address of the GPU machine's ComfyUI API.
3. Export a working ComfyUI API-format workflow to `workflow.json` and mount it at `/config/workflow.json`.
4. In that workflow, use these exact placeholder strings in node input values:
   - `{{PROMPT}}`
   - `{{NEGATIVE_PROMPT}}`
   - `{{REFERENCE_IMAGE}}` (the worker uploads the still image to ComfyUI first)
5. Configure `PROMPT_NODE_INPUT` and `NEGATIVE_NODE_INPUT` as `node_id.input_name` for the positive and negative prompt fields. Configure `IMAGE_NODE_INPUT` for the image loader's `image` input. The worker replaces those fields.
6. Start with `docker compose up --build -d`.

The workflow must already be tested on the GPU host and must produce a video output. This project does not download multi-gigabyte model weights automatically.

## API

All endpoints require `Authorization: Bearer <API_TOKEN>`.

- `GET /health` — API/queue health.
- `POST /jobs` — multipart form with `prompt` (required), optional `negative_prompt`, optional `reference_image` (PNG/JPEG/WebP), and optional `duration_seconds` (2–30).
- `GET /jobs/{job_id}` — queued/running/finished/failed status.
- `GET /jobs/{job_id}/result` — downloads the completed MP4.

A completed job only appears after ComfyUI has returned a video file. Errors remain visible in the job status; the API never substitutes a canned animation.

## Security and next steps

Do not expose this API publicly until HTTPS, rate limiting, user authentication, upload limits, abuse controls, and storage cleanup are configured. The included bearer token is a development gate, not a complete public-service security system. Next engineering step: validate a real Wan/LTX ComfyUI workflow on an actual GPU host, then connect the existing creation button without changing its layout.
